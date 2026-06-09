from datetime import datetime, timedelta
import requests


class Monitor:
    """
    获取prometheus监控数据
    """

    def __init__(self):
        # prometheus地址
        self.usr = "http://10.112.130.111:9091"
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
    def getNodeNum(self, step):
        # kube_node_status_capacity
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
            result['cha'] = (float(result['values'][-1][1]) - float(result['values'][-2][1])) / float(result['values'][-2][1])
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
                'container_label_io_kubernetes_pod_name=' + containerName + '})'
        inquire = self.base_url + query
        response = requests.request('GET', inquire)
        if response.status_code == 200:
            return response.json()['data']['result'][0]
        else:
            return None

    #   查询容器在指定时间段内的cpu使用率
    def getRangeCpuUsage(self, containerName, step):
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
        start = end - timedelta(days=1)
        return start, end
    #   查询容器在指定时间段内的内存使用率
    def getRangeMemoryUsage(self, containerName, step):
        start, end = self.getTime()
        start = start.timestamp()
        end = end.timestamp()
        # 将containerName用""括起来
        containerName = '"' + containerName + '"'
        duration = '&start={}&end={}&step={}'.format(start, end, step)
        query = 'sum by (container_label_io_kubernetes_pod_name) (container_memory_usage_bytes{' \
                'container_label_io_kubernetes_pod_name=' + containerName + '})'
        inquire = self.base_queryRange_url + query + duration
        response = requests.request('GET', inquire)
        if response.status_code == 200:
            return response.json()['data']['result']
        else:
            return None

    #  查询容器在指定时间段内的接收速率
    def getRangeReceiveRate(self, containerName, step):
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
            result['cha'] = (float(result['values'][-1][1]) - float(result['values'][-2][1])) / float(result['values'][-2][1])
            return result
        else:
            return None


    def getAppNum(self, step):
#         count(sum by(container) (kube_pod_container_info))
        start, end = self.getTime()
        start = start.timestamp()
        end = end.timestamp()
        duration = '&start={}&end={}&step={}'.format(start, end, step)
        query = 'count(sum by(container) (kube_pod_container_info))'
        inquire = self.base_queryRange_url + query + duration
        response = requests.request('GET', inquire)
        if response.status_code == 200:
            result = response.json()['data']['result']
            if(len(result) == 0):
                return None
            result = result[0]
            # 通过后两个数据，计算values的变化率放到result中
            result['cha'] = (float(result['values'][-1][1]) - float(result['values'][-2][1])) / float(result['values'][-2][1])
            return result
        else:
            return None


    def getAllCpuUsage(self, step):
        """
        获取所有节点CPU使用率
        :return:
        """
        start, end = self.getTime()
        start = start.timestamp()
        end = end.timestamp()
        query = 'avg(NodeCpuUsageGauge{Label="value"})'
        duration = '&start={}&end={}&step={}'.format(start, end, step)
        inquire = self.base_queryRange_url + query + duration
        response = requests.request('GET', inquire)
        if response.status_code == 200:
            result = response.json()['data']['result']
            if(len(result) == 0):
                return None
            result = result[0]
            # 通过后两个数据，计算values的变化率放到result中
            result['cha'] = (float(result['values'][-1][1]) - float(result['values'][-2][1])) / float(result['values'][-2][1])
            return result
        else:
            return None


    def getAllMemUsage(self, step):
        """
        获取所有节点内存使用率
        :return:
        """
        start, end = self.getTime()
        start = start.timestamp()
        end = end.timestamp()
        query = 'avg(NodeMemoryUsageGauge{Label="value"})'
        duration = '&start={}&end={}&step={}'.format(start, end, step)
        inquire = self.base_queryRange_url + query + duration
        print(inquire)
        response = requests.request('GET', inquire)
        if response.status_code == 200:
            result = response.json()['data']['result']
            if(len(result) == 0):
                return None
            result = result[0]
            # 通过后两个数据，计算values的变化率放到result中
            result['cha'] = (float(result['values'][-1][1]) - float(result['values'][-2][1])) / float(result['values'][-2][1])
            return result
        else:
            return None


if __name__ == "__main__":

    m = Monitor()
    print(m.up_list)
    print(m.down_list)
    print(m.getReceiveRate('alpine-8cbb48577-qp6w2'))
    # {'metric': {'container_label_io_kubernetes_pod_name': 'alpine-f8448447b-8d2zq'}, 'cha': [1697163931.48,
    # '5.73347667025009']}
    print(m.getTransmitRate('alpine-8cbb48577-qp6w2'))
    # {'metric': {'container_label_io_kubernetes_pod_name': 'alpine-f8448447b-8d2zq'}, 'cha': [1697177670.083, '0']}
    print(m.getCpuUsage('cadvisor-6v78w'))
    # {'metric': {'container_label_io_kubernetes_pod_name': 'cadvisor-6v78w'}, 'cha': [1697178603.509,
    # '3.993579121666547']}
    print(m.getMemoryUsage('alpine-8cbb48577-qp6w2'))
    # {'metric': {'container_label_io_kubernetes_pod_name': 'alpine-f8448447b-8d2zq'}, 'cha': [1697179255.66,
    # '200622080']}
    t = 60 * 60
    print(m.getRangeCpuUsage('cadvisor-6v78w', t))
    # [{'metric': {'container_label_io_kubernetes_pod_name': 'cadvisor-6v78w'}, 'values': [[1697176800,
    # '4.061843794166862'], [1697177400, '4.065445765000011'], [1697178000, '4.017645815139227'], [1697178600,
    # '3.9935791216665466']]}]
    print(m.getRangeMemoryUsage('alpine-f8448447b-8d2zq',  t))
    # [{'metric': {'container_label_io_kubernetes_pod_name': 'alpine-f8448447b-8d2zq'},
    #   'values': [[1697176800, '200962048'], [1697177400, '200962048'], [1697178000, '200953856'],
    #              [1697178600, '200622080']]}]
    print(m.getRangeReceiveRate('cadvisor-6v78w', t))
    # [{'metric': {'container_label_io_kubernetes_pod_name': 'alpine-f8448447b-8d2zq'},
    #   'values': [[1697176800, '200962048'], [1697177400, '200962048'], [1697178000, '200953856'],
    #              [1697178600, '200622080']]}]
    print(m.getRangeTransmitRate('cadvisor-6v78w', t))
    # [{'metric': {'container_label_io_kubernetes_pod_name': 'cadvisor-6v78w'}, 'values': [[1697176800,
    # '1769.8666666666666'], [1697177400, '1703.3333333333333'], [1697178000, '1827.9474017532748'], [1697178600,
    # '1804.9750000000001']]}]
    print(m.getNodeMessage())
# [{'metric': {'__name__': 'kube_node_status_capacity', 'instance': '192.168.1.10
    print(m.getNodeNum(step=t))
# [{'metric': {}, 'values': [[1697707800, '3'], [1697708400, '3'], [1697709000, '3'], [1697709600, '3']]}]
    print(m.getContainerNum(step=t))
# [{'metric': {}, 'values': [[1697707800, '19'], [1697708400, '19'], [1697709000, '19'], [1697709600, '19']]}]
    print(m.getAppNum(step=t))
# [{'metric': {}, 'values': [[1697707800, '15'], [1697708400, '15'], [1697709000, '15'], [1697709600, '15']]}]
    print(m.getAllMemUsage(step=t))
    print(m.getAllCpuUsage(step=t))
