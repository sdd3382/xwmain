from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
import pytz
import numpy as np
import time
import math
from prophet import Prophet
import pandas as pd
import datetime
import csv
import os
from datetime import datetime
import requests
import threading
from scipy.optimize import curve_fit


###监控采集模块###
class Monitor:
    """
    获取prometheus监控数据
    """
    def __init__(self):
        from django.conf import settings
        # prometheus地址
        self.usr = getattr(settings, 'PROMETHEUS_URL', "http://127.0.0.1:9091")
        # 查询接口
        self.base_url = self.usr + '/api/v1/query?query='
        # 查询时间段接口
        self.base_queryRange_url = self.usr + '/api/v1/query_range?query='
        # up状态节点列表
        self.up_list = []
        # down状态节点列表
        self.down_list = []
        self.target()

    def target(self):
        # 获取监控节点
        url = self.usr + '/api/v1/targets'
        response = requests.request('GET', url)
        if response.status_code == 200:
            targets = response.json()['data']['activeTargets']
            for target in targets:
                if target['health'] == 'up':
                    self.up_list.append(target['discoveredLabels']['__address__'])
                else:
                    self.down_list.append(target['discoveredLabels']['__address__'])
            return self.up_list
        else:
            print('Get targets status failed!')
            return None

    # 查询指定容器的当前接收速率
    def getReceiveRate(self, containerName):

        containerName = '"^' + containerName + '.*"'
        query = 'sum by (container_label_app)(irate(container_network_receive_bytes_total{' \
                'container_label_io_kubernetes_pod_name=~' + containerName + '}[10m]))'
        # print(query)
        inquire = self.base_url + query
        response = requests.request('GET', inquire)
        if response.json()['data']['result'] != []:
            return response.json()['data']['result'][0]['value'][1]  # 返回查询结果
        else:
            return None

    # 查询指定容器当前的cpu使用率
    def getCpuUsage(self, containerName):
        # 将containerName用""括起来
        containerName = '"^' + containerName + '.*"'
        # sum(container_network_transmit_bytes_total{container_label_io_kubernetes_pod_name=~"^hostname-edge.*"})
        #sum by(container_label_io_kubernetes_container_name)(irate(container_cpu_usage_seconds_total[5m])*100)
        query = 'sum by (container_label_io_kubernetes_container_name)(irate(container_cpu_usage_seconds_total{' \
                'container_label_io_kubernetes_pod_name=~' + containerName + '}[5m])*100)'
        inquire = self.base_url + query
        response = requests.request('GET', inquire)
        if response.json()['data']['result'] != []:
            # return response.json()
            return response.json()['data']['result'][0]['value'][1]
        else:
            return None

    # 查询指定容器当前的cpu额度
    def getCpuLimit(self, containerName):
        # 将containerName用""括起来
        containerName = '"' + containerName + '"'
        #sum by(container_label_io_kubernetes_container_name)(container_spec_cpu_quota / container_spec_cpu_period)
        query = 'sum by (container_label_io_kubernetes_container_name)(container_spec_cpu_quota / container_spec_cpu_period {' \
                'container_label_io_kubernetes_container_name=' + containerName + '})'
        inquire = self.base_url + query
        response = requests.request('GET', inquire)
        if response.json()['data']['result'] != []:
            # return response.json()
            return response.json()['data']['result'][0]['value'][1]
        else:
            return None

    # 查询指定容器当前的内存使用率
    def getMemoryUsage(self, containerName):
        # 将containerName用""括起来
        containerName = '"^' + containerName + '.*"'
        # container_memory_usage_bytes
        # sum by (container_label_io_kubernetes_container_name) (container_memory_usage_bytes)
        query = 'sum by (container_label_io_kubernetes_container_name)(container_memory_usage_bytes{' \
                'container_label_io_kubernetes_pod_name=~' + containerName + '})'
        inquire = self.base_url + query
        response = requests.request('GET', inquire)
        if response.json()['data']['result'] != []:
            return response.json()['data']['result'][0]['value'][1]
        else:
            return None


    # 查询指定容器当前的内存额度
    def getMemoryLimit(self, containerName):
        # 将containerName用""括起来
        containerName = '"' + containerName + '"'
        # container_spec_memory_limit_bytes
        # sum by(container_label_io_kubernetes_container_name)(container_spec_memory_limit_bytes)
        query = 'sum by (container_label_io_kubernetes_container_name)(container_spec_memory_limit_bytes{' \
                'container_label_io_kubernetes_container_name=' + containerName + '})'
        inquire = self.base_url + query
        response = requests.request('GET', inquire)
        if response.json()['data']['result'] != []:
            return response.json()['data']['result'][0]['value'][1]
        else:
            return None

class Predict:
    def sysload(cpu_usage, memory_usage, weight_resources_map):
        #设置系统综合负载影响因素权重
        wc = weight_resources_map['C'];
        wm = weight_resources_map['M'];
        #计算系统的综合负载
        l = cpu_usage*wc+ memory_usage*wm
        return l

    ###长周期预测模块###
    def predict(filepath, n):
        df = pd.read_csv(filepath)
        m = Prophet(changepoint_prior_scale=0.01).fit(df)
        future = m.make_future_dataframe(periods=n, freq='s')
        fcst = m.predict(future)
        result = int(fcst[['yhat']].tail(300).max())
        return result if result>0 else 0

    ###短周期拟合模块###
    def nonlinear_model(x, a, b):
        return a * np.exp(b * x)

    def fit(traffic, load, forcast):
        x = np.array(traffic)
        y = np.array(load)
        # z1 = np.polyfit(x, y, 2)  # 用3次多项式拟合，输出系数从高到0
        # p1 = np.poly1d(z1)  # 使用次数合成多项式
        # return p1(forcast) if p1(forcast)>0 else 0
        # 执行拟合
        params, covariance = curve_fit(Predict.nonlinear_model, x, y)
        # 提取拟合的参数
        a, b = params
        return Predict.nonlinear_model(forcast, a, b) if Predict.nonlinear_model(forcast, a, b) > 0 else 0

class DeploymentView:

    load_history = []  # 负载情况历史值
    traffic_history = []  # 服务流量历史值


    def Autoscaling(self, containerName, num__current,
                    weight_resources_map, threshold_scale, step_scaling, max_min_num):

        ###TODO:流量记录信息
        path = "apps/scaling/" + containerName + ".csv"
        csvfile = open(path, "a+", newline='')
        writer = csv.writer(csvfile)
        if not os.path.getsize(path):
            writer.writerow(['ds','y'])

        ###TODO:采集监控模块
        m = Monitor()
        traffic = float(m.getReceiveRate(containerName))
        cpu = float(m.getCpuUsage(containerName)) / float(m.getCpuLimit(containerName)) * 100
        memory = float(m.getMemoryUsage(containerName)) / float(m.getMemoryLimit(containerName)) * 100
        DeploymentView.load_history.append(Predict.sysload(cpu, memory, weight_resources_map))
        ##TODO:负载序列
        DeploymentView.traffic_history.append(traffic)
        ##TODO:流量序列
        timing = datetime.now().strftime('%m/%d/%Y %H:%M:%S')
        writer.writerow([timing, traffic])
        csvfile.close()

        ###TODO:指标预测模块
        # 每10s采集一次数据，每5min进行一次预测，数据长度为30
        if len(DeploymentView.load_history) >= 90:
            # 长周期预测
            forcast = Predict.predict(path, 300)

            # 短周期拟合
            predictResult = Predict.fit(DeploymentView.traffic_history, DeploymentView.load_history, forcast)

            print("预测流量：" + str(forcast) + "\n" + "预测负载：" + str(predictResult))

        ###TODO:伸缩决策模块
            if predictResult >= threshold_scale[0]:
                scale_result = min(math.ceil(num__current * step_scaling[0]), max_min_num[0])
                scale_result = max(scale_result, max_min_num[1])
            elif predictResult <= threshold_scale[1]:
                scale_result = max(math.ceil(num__current * step_scaling[1]), max_min_num[1])
                scale_result = min(scale_result, max_min_num[0])

            # 周期结束，归零
            DeploymentView.load_history = []
            DeploymentView.traffic_history = []
        else:
            return -1

        return scale_result

class Deployment(APIView):

    monitor = Monitor();
    def post(self, request):
        namespace = request.data.get("namespace")
        apiserver_client = settings.APISERVER_CLIENT
        v1 = apiserver_client.AppsV1Api()
        ret = v1.list_namespaced_deployment(
            namespace=namespace
        )
        deploymentinf = []
        for item in ret.to_dict().get('items'):
            replicasStatus = ""
            if item.get('status').get('ready_replicas') == item.get('status').get('replicas'):
                replicasStatus = "Ready"
            elif item.get('status').get('ready_replicas') == 0:
                replicasStatus = "NotReady"
            else:
                replicasStatus = "Partially ready"

            temp = {
                'name': item.get('metadata').get('name'),
                'id': item.get('metadata').get('uid'),
                'replicas': item.get('status').get('replicas'),
                'readyReplicas': item.get('status').get('ready_replicas'),
                'replicasStatus': replicasStatus,
                'cpuUsage': self.monitor.getCpuUsage(item.get('metadata').get('name')),
                'cpuLimit': self.monitor.getCpuLimit(item.get('metadata').get('name')),
                'memoryUsage': self.monitor.getMemoryUsage(item.get('metadata').get('name')),
                'memoryLimit': self.monitor.getMemoryLimit(item.get('metadata').get('name')),
                'receiveRate': self.monitor.getReceiveRate(item.get('metadata').get('name')),
                'creationTimestamp': item.get('metadata').get('creation_timestamp'),
                'age': str(datetime.now(tz=pytz.UTC) - item.get('metadata').get('creation_timestamp'))
            }
            if temp["name"] == "coredns":
                temp["receiveRate"] = self.getCoreDNSReceiveRate()
            deploymentinf.append(temp)
        return Response(deploymentinf, status=status.HTTP_200_OK)
    def getCoreDNSReceiveRate(self):
        containerName = "kube-dns"
        containerName = '"' + containerName + '"'
        query = 'sum by (container_label_app)(irate(container_network_receive_bytes_total{' \
                'container_label_k8s_app=' + containerName + '}[10m]))'
        print(query)
        from django.conf import settings
        self.usr = getattr(settings, 'PROMETHEUS_URL', "http://127.0.0.1:9091")
        # 查询接口
        self.base_url = self.usr + '/api/v1/query?query='

        inquire = self.base_url + query
        response = requests.request('GET', inquire)
        if response.json()['data']['result'] != []:
            return response.json()['data']['result'][0]['value'][1]  # 返回查询结果
        else:
            return None

class MyThread(threading.Thread):
    def __init__(self,namespace,deployment_name,weight_resources_map,threshold_scale,step_scaling,max_min_num):
        super().__init__()
        self.name = deployment_name
        self.namespace =namespace
        self.deployment_name = deployment_name
        self.weight_resources_map = weight_resources_map
        self.threshold_scale = threshold_scale
        self.step_scaling = step_scaling
        self.max_min_num = max_min_num
        self._stop_event = threading.Event()

    def stop(self):
        self._stop_event.set()

    def run(self):
        print("子线程执行中")
        # 在子线程中运行Python代码
        # 创建Kubernetes的API客户端对象
        apiserver_client = settings.APISERVER_CLIENT
        # 创建部署对象的API客户端
        apps_v1_api = apiserver_client.AppsV1Api()
        # 查询部署对象的信息
        deployment = apps_v1_api.read_namespaced_deployment(name=self.deployment_name, namespace=self.namespace)

        while not self._stop_event.is_set():
            d = DeploymentView()
            replicas = deployment.spec.replicas
            print("正在运行" + str(len(d.load_history) + 1))
            print("replicas = " + str(replicas))
            time.sleep(1)
            result = d.Autoscaling(self.deployment_name, replicas, self.weight_resources_map, self.threshold_scale, self.step_scaling,
                                   self.max_min_num)
            print("result = " + str(result))
            print("------------------------")
            if result > 0 & deployment.spec.replicas != result:
                # 更新副本数
                deployment.spec.replicas = result
                # 执行更新操作
                apps_v1_api.replace_namespaced_deployment(name=self.deployment_name, namespace=self.namespace, body=deployment)

class ThreadOpen(APIView):

    def post(self, request):
        thread_name = request.data.get("deployment_name")
        for thread in threading.enumerate():
            if isinstance(thread, MyThread) and thread.name == thread_name:
                thread.stop()
                thread.join()
                DeploymentView.load_history = []
                DeploymentView.traffic_history = []
        namespace = request.data.get("namespace")
        deployment_name = request.data.get("deployment_name")
        weight_resources_map = request.data.get("weight_resources_map")
        threshold_scale = request.data.get("threshold_scale")
        step_scaling = request.data.get("step_scaling")
        max_min_num = request.data.get("max_min_num")

        my_thread = MyThread(namespace,deployment_name,weight_resources_map,threshold_scale,step_scaling,max_min_num)
        my_thread.start()

        return Response(f"扩缩容{thread_name}开启", status=status.HTTP_200_OK)



class ThreadClose(APIView):
    def post(self, request):
        thread_name = request.data.get("deployment_name")
        for thread in threading.enumerate():
            if isinstance(thread, MyThread) and thread.name == thread_name:
                thread.stop()
                thread.join()
                DeploymentView.load_history = []
                DeploymentView.traffic_history = []
                return Response("扩缩容关闭", status=status.HTTP_200_OK)
        return Response("扩缩容未开启", status=status.HTTP_200_OK)