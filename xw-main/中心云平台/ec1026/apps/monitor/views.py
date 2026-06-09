from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
import requests
import os
from datetime import datetime, timedelta# Create your views here.

# Prevent workers from hanging indefinitely when Token/Pod APIs are unreachable (Gunicorn will abort with SystemExit).
_DEFAULT_INTERNAL_HTTP_TIMEOUT = 15


class Monitor1:
    """
    鑾峰彇prometheus鐩戞帶鏁版嵁
    """

    def __init__(self):
        # prometheus鍦板潃
        self.usr = getattr(settings, 'PROMETHEUS_URL', "http://127.0.0.1:9091")
        # 鏌ヨ鎺ュ彛
        self.base_url = self.usr + '/api/v1/query?query='
        # 鏌ヨ鏃堕棿娈垫帴鍙?
        self.base_queryRange_url = self.usr + '/api/v1/query_range?query='
        # up鐘舵€佽妭鐐瑰垪琛?
        self.up_list = []
        # down鐘舵€佽妭鐐瑰垪琛?
        self.down_list = []
        self.target()
        self.count = 0
        self.nodeMessage = {}
        self.ContainerToNode = {}

    def getMesg(self):
        """Load pod→node and node capacity from API/Prometheus; refresh when caches are empty."""
        if self.count != 0 and self.nodeMessage and self.ContainerToNode:
            return
        try:
            _, node_memory = self.GetNodeMessget()
            self.nodeMessage = node_memory or {}
            self.ContainerToNode = self.getContainerNode() or {}
        except Exception as e:
            print(f'getMesg error: {e}')
            self.nodeMessage = self.nodeMessage or {}
            self.ContainerToNode = self.ContainerToNode or {}
        self.count += 1

    def delStep(self, step):
        return step * 3600

    def target(self):
        # 鑾峰彇鐩戞帶鑺傜偣
        url = self.usr + '/api/v1/targets'
        try:
            response = requests.request('GET', url, timeout=3)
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
        except Exception as e:
            print(f'Get targets Request Error: {e}')
            return None

    def getNodeNum(self, step):
        # kube_node_status_capacity
        step = self.delStep(step)
        query = 'sum(kube_node_info)'
        start, end = self.getTime()
        start = start.timestamp()
        end = end.timestamp()
        # 灏哻ontainerName鐢?"鎷捣鏉?
        duration = '&start={}&end={}&step={}'.format(start, end, step)
        inquire = self.base_queryRange_url + query + duration
        response = requests.request('GET', inquire)
        if response.status_code == 200:
            result = response.json()['data']['result']
            if (len(result) == 0):
                return None
            result = result[0]
            # 閫氳繃鍚庝袱涓暟鎹紝璁＄畻values鐨勫彉鍖栫巼鏀惧埌result涓?
            print(result)
            # 安全计算变化率：确保有足够的点且分母不为 0
            if len(result.get('values', [])) >= 2 and float(result['values'][-2][1]) != 0:
                result['cha'] = (float(result['values'][-1][1]) - float(result['values'][-2][1])) / float(
                    result['values'][-2][1])
            else:
                result['cha'] = 0.0
            return result
        else:
            return None

    def getNodeMessage(self):
        # kube_node_status_capacity
        query = 'kube_node_status_capacity'
        inquire = self.base_url + query
        try:
            response = requests.request(
                'GET', inquire,
                timeout=getattr(settings, 'MONITOR_INTERNAL_HTTP_TIMEOUT', _DEFAULT_INTERNAL_HTTP_TIMEOUT),
            )
        except requests.RequestException as e:
            print(f'getNodeMessage failed: {e}')
            return None
        if response.status_code == 200:
            return response.json()['data']['result']
        else:
            return None

    # 鏌ヨ鎸囧畾瀹瑰櫒鐨勫綋鍓嶆帴鏀堕€熺巼
    def getReceiveRate(self, containerName):

        containerName = '"' + containerName + '"'
        query = 'sum by (container_label_io_kubernetes_pod_name)(irate(container_network_receive_bytes_total{' \
                'container_label_io_kubernetes_pod_name=' + containerName + '}[10m]) / 1000)'
        inquire = self.base_url + query
        response = requests.request('GET', inquire)
        if response.status_code == 200:
            return response.json()['data']['result'][0]  # 杩斿洖鏌ヨ缁撴灉
        else:
            return None

    # 鏌ヨ鎸囧畾瀹瑰櫒鐨勫綋鍓嶅彂閫侀€熺巼
    def getTransmitRate(self, containerName):

        containerName = '"' + containerName + '"'
        query = 'sum by (container_label_io_kubernetes_pod_name)(irate(container_network_transmit_bytes_total{' \
                'container_label_io_kubernetes_pod_name=' + containerName + '}[10m]) / 1000)'
        inquire = self.base_url + query
        response = requests.request('GET', inquire)
        if response.status_code == 200:
            result = response.json().get('data', {}).get('result', [])
            if not result:
                return None
            return result[0]
        else:
            return None

    # 鏌ヨ鎸囧畾瀹瑰櫒褰撳墠鐨刢pu浣跨敤鐜?
    def getCpuUsage(self, containerName):
        # 灏哻ontainerName鐢?"鎷捣鏉?
        containerName = '"' + containerName + '"'

        # sum by (container_label_io_kubernetes_pod_name)(irate(container_cpu_usage_seconds_total[5m])*100)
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

    # 鏌ヨ鎸囧畾瀹瑰櫒褰撳墠鐨勫唴瀛樹娇鐢ㄧ巼
    def getMemoryUsage(self, containerName):
        self.getMesg()
        quoted = '"' + containerName + '"'
        node_name = self.ContainerToNode.get(containerName, containerName)
        node_mem = self.nodeMessage.get(node_name)
        query = None
        if node_mem is not None:
            try:
                denom = float(node_mem)
                if denom > 0:
                    query = (
                        'sum by (container_label_io_kubernetes_pod_name) '
                        '(container_memory_usage_bytes{container_label_io_kubernetes_pod_name=' + quoted
                        + '} / ' + str(denom) + ')*100'
                    )
            except (TypeError, ValueError):
                pass
        if query is None:
            query = (
                'sum by (container_label_io_kubernetes_pod_name) '
                '(container_memory_usage_bytes{container_label_io_kubernetes_pod_name=' + quoted
                + '} / 1000000)'
            )
        inquire = self.base_url + query
        response = requests.request('GET', inquire)
        if response.status_code == 200:
            result = response.json().get('data', {}).get('result', [])
            if not result:
                return None
            return result[0]
        else:
            return None
    def getRangeCpuUsage(self, containerName, step):
        step = self.delStep(step)
        start, end = self.getTime()
        start = start.timestamp()
        end = end.timestamp()
        # 灏哻ontainerName鐢?"鎷捣鏉?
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
        # 璁剧疆end涓哄綋鍓嶆椂闂达紝start涓烘槰澶?
        end = datetime.now()
        start = end - timedelta(days=0, hours=23, minutes=0, seconds=0)
        return start, end

    #   鏌ヨ瀹瑰櫒鍦ㄦ寚瀹氭椂闂存鍐呯殑鍐呭瓨浣跨敤鐜?
    def getRangeMemoryUsage(self, containerName, step):
        step = self.delStep(step)
        start, end = self.getTime()
        start = start.timestamp()
        end = end.timestamp()
        containerName = '"' + containerName + '"'
        duration = '&start={}&end={}&step={}'.format(start, end, step)
        query = 'sum by (container_label_io_kubernetes_pod_name) (container_memory_usage_bytes{' \
                'container_label_io_kubernetes_pod_name=' + containerName + '} / 1000000)'
        inquire = self.base_queryRange_url + query + duration
        try:
            response = requests.request(
                'GET', inquire,
                timeout=getattr(settings, 'MONITOR_INTERNAL_HTTP_TIMEOUT', _DEFAULT_INTERNAL_HTTP_TIMEOUT),
            )
        except requests.RequestException as e:
            print(f'getRangeMemoryUsage Prometheus request failed: {e}')
            return None
        if response.status_code == 200:
            return response.json().get('data', {}).get('result', [])
        else:
            return None
    def getRangeReceiveRate(self, containerName, step):
        step = self.delStep(step)
        start, end = self.getTime()
        start = start.timestamp()
        end = end.timestamp()
        # 灏哻ontainerName鐢?"鎷捣鏉?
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

    # 鏌ヨ瀹瑰櫒鍦ㄦ寚瀹氭椂闂存鍐呯殑鍙戦€侀€熺巼
    def getRangeTransmitRate(self, containerName, step):
        step = self.delStep(step)
        start, end = self.getTime()
        start = start.timestamp()
        end = end.timestamp()
        # 灏哻ontainerName鐢?"鎷捣鏉?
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
            # 閫氳繃鍚庝袱涓暟鎹紝璁＄畻values鐨勫彉鍖栫巼鏀惧埌result涓?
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
            # 閫氳繃鍚庝袱涓暟鎹紝璁＄畻values鐨勫彉鍖栫巼鏀惧埌result涓?
            result['cha'] = (float(result['values'][-1][1]) - float(result['values'][-2][1])) / float(
                result['values'][-2][1])
            return result
        else:
            return None

    def getAllCpuUsage(self, step):
        """
        鑾峰彇鎵€鏈夎妭鐐笴PU浣跨敤鐜?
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
            # 閫氳繃鍚庝袱涓暟鎹紝璁＄畻values鐨勫彉鍖栫巼鏀惧埌result涓?
            # 安全计算变化率：确保有足够的点且分母不为 0
            if len(result.get('values', [])) >= 2 and float(result['values'][-2][1]) != 0:
                result['cha'] = (float(result['values'][-1][1]) - float(result['values'][-2][1])) / float(
                    result['values'][-2][1])
            else:
                result['cha'] = 0.0
            return result
        else:
            return None

    def getAllMemUsage(self, step):
        """
        鑾峰彇鎵€鏈夎妭鐐瑰唴瀛樹娇鐢ㄧ巼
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
            # 閫氳繃鍚庝袱涓暟鎹紝璁＄畻values鐨勫彉鍖栫巼鏀惧埌result涓?
            # 安全计算变化率：确保有足够的点且分母不为 0
            if len(result.get('values', [])) >= 2 and float(result['values'][-2][1]) != 0:
                result['cha'] = (float(result['values'][-1][1]) - float(result['values'][-2][1])) / float(
                    result['values'][-2][1])
            else:
                result['cha'] = 0.0
            return result
        else:
            return None

    def getAllTransmit(self):
        #         sum(container_network_transmit_packets_total{container_label_io_kubernetes_pod_uid=~".+"})
        # 鍙幏鍙栧綋鍓嶆暟鎹嵆鍙?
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
        # 灏哻ontainerName鐢?"鎷捣鏉?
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
        # 灏哻ontainerName鐢?"鎷捣鏉?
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
        # 鑾峰彇鐩戞帶鑺傜偣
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
        base_url = "http://127.0.0.1:8000"
        url = base_url.rstrip("/") + "/api/token/"
        data = {
            "username": "root",
            "password": "123456"
        }
        try:
            response = requests.post(
                url, data=data, timeout=getattr(settings, 'MONITOR_INTERNAL_HTTP_TIMEOUT', _DEFAULT_INTERNAL_HTTP_TIMEOUT)
            )
        except requests.RequestException as e:
            print(f'getToken request failed: {e}')
            return None
        if response.status_code == 200:
            try:
                return response.json().get("access")
            except ValueError:
                return None
        return None

    def getPod(self):
        base_url = "http://127.0.0.1:8000"
        url = base_url.rstrip("/") + "/pod/pod/"
#       娣诲姞Authenication
        token = self.getToken()
        if not token:
            return None
        headers = {
            "Authorization": "Bearer " + token
        }
        try:
            response = requests.get(
                url, headers=headers, timeout=getattr(settings, 'MONITOR_INTERNAL_HTTP_TIMEOUT', _DEFAULT_INTERNAL_HTTP_TIMEOUT)
            )
        except requests.RequestException as e:
            print(f'getPod request failed: {e}')
            return None
        if response.status_code == 200:
            try:
                return response.json()
            except ValueError:
                return None
        try:
            print(response.json())
        except ValueError:
            print(f'getPod non-JSON response status={response.status_code}')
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
