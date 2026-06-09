from datetime import datetime, timedelta
import requests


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

    def delStep(self, step):
        return step * 3600

    def alerts(self):
        # 获取监控节点
        url = self.usr + '/api/v1/alerts'
        response = requests.request('GET', url)
        if response.status_code == 200:
            return response.json()['data']['alerts']
        else:
            return None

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
                'container_label_io_kubernetes_pod_name=' + containerName + '}[10m]))'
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
                'container_label_io_kubernetes_pod_name=' + containerName + '}[10m]))'
        inquire = self.base_url + query
        response = requests.request('GET', inquire)
        if response.status_code == 200:
            return response.json()['data']['result'][0]
        else:
            return None

    # 查询指定容器当前的cpu使用率
    def getCpuUsage(self, containerName):
        # 将containerName用""括起来
        containerName = '"' + containerName + '"'

        # sum by (container_label_io_kubernetes_pod_name)(irate(container_cpu_usage_seconds_total[5m])*100)
        query = 'sum by (container_label_io_kubernetes_pod_name)(irate(container_cpu_usage_seconds_total{' \
                'container_label_io_kubernetes_pod_name=' + containerName + '}[5m])*100)'
        inquire = self.base_url + query
        response = requests.request('GET', inquire)
        if response.status_code == 200:
            return response.json()['data']['result'][0]
        else:
            return None

    # 查询指定容器当前的内存使用率
    def getMemoryUsage(self, containerName):
        # 将containerName用""括起来
        containerName = '"' + containerName + '"'
        # container_memory_usage_bytes
        # sum by (container_label_io_kubernetes_pod_name) (container_memory_usage_bytes)
        query = 'sum by (container_label_io_kubernetes_pod_name) (container_memory_usage_bytes{' \
                'container_label_io_kubernetes_pod_name=' + containerName + '}  / 1000000)'
        inquire = self.base_url + query
        response = requests.request('GET', inquire)
        if response.status_code == 200:
            return response.json()['data']['result'][0]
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
        start = end - timedelta(days=0, hours=6, minutes=0, seconds=0)
        return start, end

    #   查询容器在指定时间段内的内存使用率
    def getRangeMemoryUsage(self, containerName, step):
        step = self.delStep(step)
        start, end = self.getTime()
        start = start.timestamp()
        end = end.timestamp()
        # 将containerName用""括起来
        containerName = '"' + containerName + '"'
        duration = '&start={}&end={}&step={}'.format(start, end, step)
        query = 'sum by (container_label_io_kubernetes_pod_name) (container_memory_usage_bytes{' \
                'container_label_io_kubernetes_pod_name=' + containerName + '} / 1000000)'
        inquire = self.base_queryRange_url + query + duration
        response = requests.request('GET', inquire)
        if response.status_code == 200:
            return response.json()['data']['result']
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
                'container_label_io_kubernetes_pod_name=' + containerName + '}[10m]))'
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
                'container_label_io_kubernetes_pod_name=' + containerName + '}[10m]))'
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
        query = 'avg(NodeCpuUsageGauge{Label="value"})'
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
        query = 'avg(NodeMemoryUsageGauge{Label="value"}  / 1000000)'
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
        print(inquire)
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
                'container_label_io_kubernetes_container_name=' + svcName + '}[5m])*100)'
        inquire = self.base_queryRange_url + query + duration
        print(inquire)
        response = requests.request('GET', inquire)
        if response.status_code == 200:
            return response.json()['data']['result']
        else:
            return None


if __name__ == "__main__":
    m = Monitor()
    print(m.alerts())
    # print(m.up_list)
    # print(m.down_list)
    # # 获取节点
    # print(m.getNodeNum(1))
    # print(m.getReceiveRate("cadvisor-mjz9m"))
    # print(m.getTransmitRate("cadvisor-mjz9m"))
    # print(m.getCpuUsage("cadvisor-mjz9m"))
    # print(m.getMemoryUsage("cadvisor-mjz9m"))
    # print(m.getRangeCpuUsage("cadvisor-mjz9m", 1))
    # print(m.getRangeMemoryUsage("cadvisor-mjz9m", 1))
    # print(m.getRangeReceiveRate("cadvisor-mjz9m", 1))
    # print(m.getRangeTransmitRate("cadvisor-mjz9m", 1))
    # print(m.getContainerNum(1))
    # print(m.getAppNum(1))
    # print(m.getAllCpuUsage(1))
    # print(m.getAllMemUsage(1))
    # print(m.getAllTransmit())
    # print(m.getSVCCPUUsage("cadvisor", 1))
    # print(m.getSVCMemsage("cadvisor", 1))
