from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
import requests
from datetime import datetime, timedelta# Create your views here.

class Monitor1:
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
        self.count = 0

    def getMesg(self):
        if(self.count == 0):
            _, self.nodeMessage = self.GetNodeMessget()
            self.ContainerToNode = self.getContainerNode()
            self.count += 1
    def delStep(self, step):
        return step * 3600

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

    def getNodeNum(self, step):
        # kube_node_status_capacity
        step = self.delStep(step)
        query = 'sum(kube_node_info)'
        start, end = self.getTime()
        start = start.timestamp()
        end = end.timestamp()
        # 将containerName用""括起来
        duration = '&start={}&end={}&step={}'.format(start, end, step)
        inquire = self.base_queryRange_url + query + duration
        response = requests.request('GET', inquire)
        if response.status_code == 200:
            result = response.json()['data']['result']
            if (len(result) == 0):
                return None
            result = result[0]
            # 通过后两个数据，计算values的变化率放到result中
            print(result)
            result['cha'] = (float(result['values'][-1][1]) - float(result['values'][-2][1])) / float(
                result['values'][-2][1])
            return result
        else:
            return None

    def getNodeMessage(self):
        # kube_node_status_capacity
        query = 'kube_node_status_capacity'
        inquire = self.base_url + query
        response = requests.request('GET', inquire)
        if response.status_code == 200:
            return response.json()['data']['result']
        else:
            return None

    # 查询指定容器的当前接收速率
    def getReceiveRate(self, containerName):

        containerName = '"' + containerName + '"'
        query = 'sum by (container_label_io_kubernetes_pod_name)(irate(container_network_receive_bytes_total{' \
                'container_label_io_kubernetes_pod_name=' + containerName + '}[10m]) / 1000)'
        inquire = self.base_url + query
        response = requests.request('GET', inquire)
        if response.status_code == 200:
            return response.json()['data']['result'][0]  # 返回查询结果
        else:
            return None

    # 查询指定容器的当前发送速率
    def getTransmitRate(self, containerName):

        containerName = '"' + containerName + '"'
        query = 'sum by (container_label_io_kubernetes_pod_name)(irate(container_network_transmit_bytes_total{' \
                'container_label_io_kubernetes_pod_name=' + containerName + '}[10m]) / 1000)'
        inquire = self.base_url + query
        response = requests.request('GET', inquire)
        if response.status_code == 200:
            return response.json()['data']['result'][0]
        else:
            return None

    # 查询指定容器当前的cpu使用率
    def getCpuUsage(self, containerName):
        containerName = '"' + containerName + '"'
        query = 'sum by (container_label_io_kubernetes_pod_name)(irate(container_cpu_usage_seconds_total{' \
                'container_label_io_kubernetes_pod_name=' + containerName + '}[5m])*100)'
        inquire = self.base_url + query
        response = requests.request('GET', inquire)
        if response.status_code == 200:
            result = response.json().get('data', {}).get('result', [])
            if not result:
                return None
            return result[0]
        else:
            return None
    # 查询指定容器当前的内存使用率
    def getMemoryUsage(self, containerName):
        self.getMesg()
        node_name = self.ContainerToNode.get(containerName, containerName)
        nodeMem = self.nodeMessage.get(node_name)
        if nodeMem is None:
            return None
        containerName = '"' + containerName + '"'

        query = 'sum by (container_label_io_kubernetes_pod_name) (container_memory_usage_bytes{' \
                'container_label_io_kubernetes_pod_name=' + containerName + '}  / ' + str(nodeMem) + ')' + '*100'
        inquire = self.base_url + query
        response = requests.request('GET', inquire)
        if response.status_code == 200:
            result = response.json().get('data', {}).get('result', [])
            if not result:
                return None
            return result[0]
        else:
            return None
    #   查询容器在指定时间段内的cpu使用率
    def getRangeCpuUsage(self, containerName, step):
        step = self.delStep(step)
        start, end = self.getTime()
        start = start.timestamp()
        end = end.timestamp()
        # 将containerName用""括起来
        containerName = '"' + containerName + '"'
        duration = '&start={}&end={}&step={}'.format(start, end, step)
        query = 'sum by (container_label_io_kubernetes_pod_name)(irate(container_cpu_usage_seconds_total{' \
                'container_label_io_kubernetes_pod_name=' + containerName + '}[5m])*100)'

        inquire = self.base_queryRange_url + query + duration
        response = requests.request('GET', inquire)
        if response.status_code == 200:
            return response.json()['data']['result']
        else:
            return None

    def getTime(self):
        # 设置end为当前时间，start为昨天
        end = datetime.now()
        start = end - timedelta(days=0, hours=23, minutes=0, seconds=0)
        return start, end

    #   查询容器在指定时间段内的内存使用率
    def getRangeMemoryUsage(self, containerName, step):
        self.getMesg()
        step = self.delStep(step)
        start, end = self.getTime()
        start = start.timestamp()
        end = end.timestamp()
        node_name = self.ContainerToNode.get(containerName, containerName)
        nodeMem = self.nodeMessage.get(node_name)
        if nodeMem is None:
            return None
        containerName = '"' + containerName + '"'
        duration = '&start={}&end={}&step={}'.format(start, end, step)
        query = 'sum by (container_label_io_kubernetes_pod_name) (container_memory_usage_bytes{' \
                'container_label_io_kubernetes_pod_name=' + containerName + '} / 1000000)'
        inquire = self.base_queryRange_url + query + duration
        response = requests.request('GET', inquire)
        if response.status_code == 200:
            return response.json().get('data', {}).get('result', [])
        else:
            return None

    #  查询容器在指定时间段内的接收速率
    def getRangeReceiveRate(self, containerName, step):
        step = self.delStep(step)
        start, end = self.getTime()
        start = start.timestamp()
        end = end.timestamp()
        # 将containerName用""括起来
        containerName = '"' + containerName + '"'
        duration = '&start={}&end={}&step={}'.format(start, end, step)
        query = 'sum by (container_label_io_kubernetes_pod_name)(irate(container_network_receive_bytes_total{' \
                'container_label_io_kubernetes_pod_name=' + containerName + '}[10m]) / 1000)'
        print(query)
        inquire = self.base_queryRange_url + query + duration
        response = requests.request('GET', inquire)
        if response.status_code == 200:
            return response.json()['data']['result']
        else:
            return None

    # 查询容器在指定时间段内的发送速率
    def getRangeTransmitRate(self, containerName, step):
        step = self.delStep(step)
        start, end = self.getTime()
        start = start.timestamp()
        end = end.timestamp()
        # 将containerName用""括起来
        containerName = '"' + containerName + '"'
        duration = '&start={}&end={}&step={}'.format(start, end, step)
        query = 'sum by (container_label_io_kubernetes_pod_name)(irate(container_network_transmit_bytes_total{' \
                'container_label_io_kubernetes_pod_name=' + containerName + '}[10m]) / 1000)'
        inquire = self.base_queryRange_url + query + duration
        response = requests.request('GET', inquire)
        if response.status_code == 200:
            return response.json()['data']['result']
        else:
            return None

    def getContainerNum(self, step):
        step = self.delStep(step)
        start, end = self.getTime()
        start = start.timestamp()
        end = end.timestamp()
        duration = '&start={}&end={}&step={}'.format(start, end, step)
        query = 'sum(kube_pod_container_info)'
        inquire = self.base_queryRange_url + query + duration
        response = requests.request('GET', inquire)
        if response.status_code == 200:
            result = response.json()['data']['result']
            if (len(result) == 0):
                return None
            result = result[0]
            # 通过后两个数据，计算values的变化率放到result中
            result['cha'] = (float(result['values'][-1][1]) - float(result['values'][-2][1])) / float(
                result['values'][-2][1])
            return result
        else:
            return None

    def getAppNum(self, step):
        #         count(sum by(container) (kube_pod_container_info))
        step = self.delStep(step)
        start, end = self.getTime()
        start = start.timestamp()
        end = end.timestamp()
        duration = '&start={}&end={}&step={}'.format(start, end, step)
        query = 'count(sum by(container) (kube_pod_container_info))'
        inquire = self.base_queryRange_url + query + duration
        response = requests.request('GET', inquire)
        if response.status_code == 200:
            result = response.json()['data']['result']
            if (len(result) == 0):
                return None
            result = result[0]
            # 通过后两个数据，计算values的变化率放到result中
            result['cha'] = (float(result['values'][-1][1]) - float(result['values'][-2][1])) / float(
                result['values'][-2][1])
            return result
        else:
            return None

    def getAllCpuUsage(self, step):
        """
        获取所有节点CPU使用率
        :return:
        """
        step = self.delStep(step)
        start, end = self.getTime()
        start = start.timestamp()
        end = end.timestamp()
        query = 'sum(NodeCpuUsageGauge{Label="value"}) / 1000'
        duration = '&start={}&end={}&step={}'.format(start, end, step)
        inquire = self.base_queryRange_url + query + duration
        response = requests.request('GET', inquire)
        if response.status_code == 200:
            result = response.json()['data']['result']
            if (len(result) == 0):
                return None
            result = result[0]
            # 通过后两个数据，计算values的变化率放到result中
            result['cha'] = (float(result['values'][-1][1]) - float(result['values'][-2][1])) / float(
                result['values'][-2][1])
            return result
        else:
            return None

    def getAllMemUsage(self, step):
        """
        获取所有节点内存使用率
        :return:
        """
        step = self.delStep(step)
        start, end = self.getTime()
        start = start.timestamp()
        end = end.timestamp()
        query = 'sum(NodeMemoryUsageGauge{Label="value"})'
        duration = '&start={}&end={}&step={}'.format(start, end, step)
        inquire = self.base_queryRange_url + query + duration
        response = requests.request('GET', inquire)
        if response.status_code == 200:
            result = response.json()['data']['result']
            if (len(result) == 0):
                return None
            result = result[0]
            # 通过后两个数据，计算values的变化率放到result中
            result['cha'] = (float(result['values'][-1][1]) - float(result['values'][-2][1])) / float(
                result['values'][-2][1])
            return result
        else:
            return None

    def getAllTransmit(self):
        #         sum(container_network_transmit_packets_total{container_label_io_kubernetes_pod_uid=~".+"})
        # 只获取当前数据即可
        query = 'sum%28container_network_transmit_packets_total%7Bcontainer_label_io_kubernetes_pod_uid%3D%7E%22.%2B%22%7D%29'
        inquire = self.base_url + query
        # print(inquire)
        response = requests.request('GET', inquire)
        if response.status_code == 200:
            print(response.json())
            result = response.json()['data']['result']
            if (len(result) == 0):
                return None
            result = result[0]
            return result
        else:
            return None

    def getSVCMemsage(self, svcName, step):

        step = self.delStep(step)
        start, end = self.getTime()
        start = start.timestamp()
        end = end.timestamp()
        # 将containerName用""括起来
        svcName = '"' + svcName + '"'
        duration = '&start={}&end={}&step={}'.format(start, end, step)
        query = 'sum by (container_label_io_kubernetes_container_name) (container_memory_usage_bytes{' \
                'container_label_io_kubernetes_container_name=' + svcName + '}  / 1000000)'
        inquire = self.base_queryRange_url + query + duration
        # print(inquire)
        response = requests.request('GET', inquire)
        if response.status_code == 200:
            return response.json()['data']['result']
        else:
            return None

    def getSVCCPUUsage(self, svcName, step):
        step = self.delStep(step)
        start, end = self.getTime()
        start = start.timestamp()
        end = end.timestamp()
        # 将containerName用""括起来
        svcName = '"' + svcName + '"'
        duration = '&start={}&end={}&step={}'.format(start, end, step)
        query = 'sum by (container_label_io_kubernetes_container_name)(irate(container_cpu_usage_seconds_total{' \
                'container_label_io_kubernetes_container_name=' + svcName + '}[5m]))'
        inquire = self.base_queryRange_url + query + duration
        # print(inquire)
        response = requests.request('GET', inquire)
        if response.status_code == 200:
            return response.json()['data']['result']
        else:
            return None

    def alerts(self):
        # 获取监控节点
        url = self.usr + '/api/v1/alerts'
        response = requests.request('GET', url)
        if response.status_code == 200:
            return response.json()['data']['alerts']
        else:
            return None

    def GetNodeMessget(self):
        nodeMessage = self.getNodeMessage()
        print(nodeMessage)
        if(nodeMessage == None):
            return None, None
        nodeCpuDict = {}
        for item in nodeMessage:
            if item["metric"]["resource"] == "cpu":
                nodeCpuDict[item["metric"]["node"]] = item["value"][1]
        nodeMemoryDict = {}
        for item in nodeMessage:
            if item["metric"]["resource"] == "memory":
                nodeMemoryDict[item["metric"]["node"]] = item["value"][1]
        return nodeCpuDict, nodeMemoryDict

    def getToken(self):
        url = "http://127.0.0.1:8000/api/token/"
        data = {
            "username": "root",
            "password": "123456"
        }
        response = requests.request("POST", url, data=data)
        if response.status_code == 200:
            return response.json()["access"]
        else:
            return None
    def getPod(self):
        url = "http://127.0.0.1:8000/pod/pod/"
#       添加Authenication
        token = self.getToken()
        headers = {
            "Authorization": "Bearer " + token
        }
        response = requests.request("GET", url, headers=headers)
        if response.status_code == 200:
            return response.json()
        else:
            print(response.json())
            return None
    def getContainerNode(self):
        listpod = self.getPod()
        podToNode = {}
        if not listpod:
            return podToNode
        for pod in listpod:
            podToNode[pod["name"]] = pod["node"]
        return podToNode
Monitor = Monitor1()

class NodeNum(APIView):
    def post(self, request):
        step = request.data.get("step")
        result = Monitor.getNodeNum(step=step)
        return Response(result, status=status.HTTP_200_OK)

class NodeMessage(APIView):

    def post(self, request):
        result = Monitor.getNodeMessage()
        return Response(result, status=status.HTTP_200_OK)

class ReceiveRate(APIView):

    def post(self, request):
        containerName = request.data.get("containerName")
        result = Monitor.getReceiveRate(containerName=containerName)
        return Response(result, status=status.HTTP_200_OK)

class TransmitRate(APIView):

    def post(self, request):
        containerName = request.data.get("containerName")
        result = Monitor.getTransmitRate(containerName=containerName)
        return Response(result, status=status.HTTP_200_OK)

class CpuUsage(APIView):

    def post(self, request):
        containerName = request.data.get("containerName")
        result = Monitor.getCpuUsage(containerName=containerName)
        return Response(result, status=status.HTTP_200_OK)

class MemoryUsage(APIView):

    def post(self, request):
        containerName = request.data.get("containerName")
        result = Monitor.getMemoryUsage(containerName=containerName)
        return Response(result, status=status.HTTP_200_OK)

class RangeCpuUsage(APIView):

    def post(self, request):
        containerName = request.data.get("containerName")
        step = request.data.get("step")
        result = Monitor.getRangeCpuUsage(containerName=containerName,step=step)
        return Response(result, status=status.HTTP_200_OK)

class RangeMemoryUsage(APIView):

    def post(self, request):
        containerName = request.data.get("containerName")
        step = request.data.get("step")
        result = Monitor.getRangeMemoryUsage(containerName=containerName,step=step)
        return Response(result, status=status.HTTP_200_OK)

class RangeReceiveRate(APIView):

    def post(self, request):
        containerName = request.data.get("containerName")
        step = request.data.get("step")
        result = Monitor.getRangeReceiveRate(containerName=containerName,step=step)
        return Response(result, status=status.HTTP_200_OK)

class RangeTransmitRate(APIView):

    def post(self, request):
        containerName = request.data.get("containerName")
        step = request.data.get("step")
        result = Monitor.getRangeTransmitRate(containerName=containerName,step=step)
        return Response(result, status=status.HTTP_200_OK)

class ContainerNum(APIView):

    def post(self, request):
        step = request.data.get("step")
        result = Monitor.getContainerNum(step=step)
        return Response(result, status=status.HTTP_200_OK)

class AppNum(APIView):

    def post(self, request):
        step = request.data.get("step")
        result = Monitor.getAppNum(step=step)
        return Response(result, status=status.HTTP_200_OK)

class AllCpuUsage(APIView):

    def post(self, request):
        step = request.data.get("step")
        result = Monitor.getAllCpuUsage(step=step)
        return Response(result, status=status.HTTP_200_OK)

class AllMemUsage(APIView):

    def post(self, request):
        step = request.data.get("step")
        result = Monitor.getAllMemUsage(step=step)
        return Response(result, status=status.HTTP_200_OK)

class AllTransmit(APIView):
    def post(self, request):
        result = Monitor.getAllTransmit()
        return Response(result, status=status.HTTP_200_OK)

class SVCMemsage(APIView):

    def post(self, request):
        svcName = request.data.get("svcName")
        step = request.data.get("step")
        result = Monitor.getSVCMemsage(svcName=svcName,step=step)
        return Response(result, status=status.HTTP_200_OK)

class SVCCPUUsage(APIView):

    def post(self, request):
        svcName = request.data.get("svcName")
        step = request.data.get("step")
        result = Monitor.getSVCCPUUsage(svcName=svcName,step=step)
        return Response(result, status=status.HTTP_200_OK)

class Alerts(APIView):

    def post(self, request):
        result = Monitor.alerts()
        return Response(result, status=status.HTTP_200_OK)
