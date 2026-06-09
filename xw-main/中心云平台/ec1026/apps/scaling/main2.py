import numpy as np
from prophet import Prophet
import pandas as pd
import requests
from datetime import datetime
import csv
import os
import math
import time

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

        containerName = '"' + containerName + '"'
        query = 'sum by (container_label_app)(irate(container_network_receive_bytes_total{' \
                'container_label_app=' + containerName + '}[10m]))'
        inquire = self.base_url + query
        response = requests.request('GET', inquire)
        if response.json()['data']['result'] != []:
            return response.json()['data']['result'][0]['value'][1]  # 返回查询结果
        else:
            return None

    # 查询指定容器当前的cpu使用率
    def getCpuUsage(self, containerName):
        # 将containerName用""括起来
        containerName = '"' + containerName + '"'

        #sum by(container_label_io_kubernetes_container_name)(irate(container_cpu_usage_seconds_total[5m])*100)
        query = 'sum by (container_label_io_kubernetes_container_name)(irate(container_cpu_usage_seconds_total{' \
                'container_label_io_kubernetes_container_name=' + containerName + '}[5m])*100)'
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
        #sum by(container_label_io_kubernetes_container_name)(container_spec_cpu_quota * container_spec_cpu_period)
        query = 'sum by (container_label_io_kubernetes_container_name)(container_spec_cpu_quota {' \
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
        containerName = '"' + containerName + '"'
        # container_memory_usage_bytes
        # sum by (container_label_io_kubernetes_container_name) (container_memory_usage_bytes)
        query = 'sum by (container_label_io_kubernetes_container_name)(container_memory_usage_bytes{' \
                'container_label_io_kubernetes_container_name=' + containerName + '})'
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
    def fit(traffic, load, forcast):
        x = np.array(traffic)
        y = np.array(load)
        z1 = np.polyfit(x, y, 3)  # 用3次多项式拟合，输出系数从高到0
        p1 = np.poly1d(z1)  # 使用次数合成多项式
        return p1(forcast) if p1(forcast)>0 else 0

class DeploymentView:

    load_history = []  # 负载情况历史值
    traffic_history = []  # 服务流量历史值


    def Autoscaling(self, containerName, num__current,
                    weight_resources_map, threshold_scale, step_scaling, max_min_num):

        ###TODO:流量记录信息
        path = containerName + ".csv"
        csvfile = open(path, "a+", newline='')
        writer = csv.writer(csvfile)
        if not os.path.getsize(path):
            writer.writerow(['ds','y'])

        ###TODO:采集监控模块
        m = Monitor()
        traffic = float(m.getReceiveRate(containerName))
        cpu = float(m.getCpuUsage(containerName))
        memory = float(m.getMemoryUsage(containerName))/(1024*1024)
        DeploymentView.load_history.append(Predict.sysload(cpu, memory, weight_resources_map))
        ##TODO:负载序列
        # print(DeploymentView.load_history)
        DeploymentView.traffic_history.append(traffic)
        ##TODO:流量序列
        # print(DeploymentView.traffic_history)
        timing = datetime.now().strftime('%d/%m/%Y %H:%M:%S')
        writer.writerow([timing, traffic])
        csvfile.close()

        ###TODO:指标预测模块
        # 每10s采集一次数据，每5min进行一次预测，数据长度为30
        if len(DeploymentView.load_history) == 30:
            # 长周期预测
            forcast = Predict.predict(path, 300)

            # 短周期拟合
            predictResult = Predict.fit(DeploymentView.traffic_history, DeploymentView.load_history, forcast)

            print("预量：" + str(forcast) + "\n" + "预测负载：测流" + str(predictResult))

        ###TODO:伸缩决策模块
            if predictResult > threshold_scale[0]:
                scale_result = min(math.ceil(num__current * step_scaling[0]), max_min_num[0])
            elif predictResult < threshold_scale[1]:
                scale_result = max(math.ceil(num__current * step_scaling[1]), max_min_num[1])

            # 周期结束，归零
            DeploymentView.load_history = []
            DeploymentView.traffic_history = []
        else:
            return "正在运行：" + str(len(DeploymentView.load_history))

        return scale_result



if __name__ == "__main__":
    # d = DeploymentView()
    # map = {'C': 0.558, 'M': 0.442}
    # while 1 == 1:
    #     time.sleep(0.1)
    #     result = d.Autoscaling("test1",4,map, [70,50],  [1.15,0.8], [10,1])
    #     print(result)

    m = Monitor()
    # cpu = float(m.getCpuUsage("test1"))/float(m.getCpuLimit("test1")) * 100
    print(m.getCpuUsage("coredns"))
    print(m.getCpuLimit("coredns"))
    print(m.getMemoryLimit("coredns"))
    print(m.getMemoryUsage("coredns"))
    print(m.getReceiveRate("coredns"))
    # memory = float(m.getMemoryUsage("test1")) / float(m.getMemoryLimit("test1")) * 100
    # print(memory)