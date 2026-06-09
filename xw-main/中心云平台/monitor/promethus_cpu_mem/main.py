from datetime import datetime
import requests
import MonitorPromethus


class Monitor:
    """
    获取prometheus监控数据
    """

    def __init__(self):
        # prometheus地址
        self.usr = "http://139.9.116.24:7004"
        self.base_url = self.usr + '/api/v1/query?query='
        self.base_queryRange_url = self.usr + '/api/v1/query_range?query='
        # up状态节点列表
        self.up_list = []
        # down状态节点列表
        self.down_list = []

    def target(self):
        """
        获取监控节点
        :return:
        """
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

    # 接收速率
    def getReceive(self):

        query = 'sum by (container_label_io_kubernetes_pod_name)(irate(container_network_receive_bytes_total[10m]))'
        inquire = self.base_url + query
        print(inquire)
        response = requests.request('GET', inquire)
        if response.status_code == 200:
            result = response.json()['data']['result'][0]
            print("原始查询结果:", response.json()['data']['result'])
            return response
        else:
            return None

    def getReceiveTime(self):

        query = 'sum by (container_label_io_kubernetes_pod_name)(irate(container_network_receive_bytes_total[10m]))'

        atime = [2023, 9, 14, 10, 20, 0]
        adt = datetime(*atime)
        # 获取该datetime对象的时间戳
        atimestamp = adt.timestamp()

        btime = [2023, 9, 14, 9, 40, 0]
        bdt = datetime(*btime)
        btimestamp = bdt.timestamp()

        step = 120

        duration = '&start={}&end={}&step={}'.format(btimestamp, atimestamp, step)
        inquire = self.base_queryRange_url + query + duration
        print(inquire)
        response = requests.request('GET', inquire)
        if response.status_code == 200:
            # result = response.json()['data']['result'][0]
            print("原始查询结果:", response.json()['data']['result'])
            return response
        else:
            return None

    def getAllCpuUsage(self, start, end, step):
        """
        获取所有节点CPU使用率
        :return:
        """
        # TODO: 优化查询语句
        query = 'sum by (instance)(irate(node_cpu_seconds_total{mode="idle"}[5m]))'
        duration = '&start={}&end={}&step={}'.format(start, end, step)
        inquire = self.base_queryRange_url + query + duration
        print(inquire)
        response = requests.request('GET', inquire)
        if response.status_code == 200:
            result = response.json()['data']['result']
            print("原始查询结果:", result)
            return result
        else:
            return None
    def getAllMemUsage(self, start, end, step):
        """
        获取所有节点内存使用率
        :return:
        """
#       TODO: 优化查询语句
        query = 'sum by (instance)(irate(node_cpu_seconds_total{mode="idle"}[5m]))'
        duration = '&start={}&end={}&step={}'.format(start, end, step)
        inquire = self.base_queryRange_url + query + duration
        print(inquire)
        response = requests.request('GET', inquire)
        if response.status_code == 200:
            result = response.json()['data']['result']
            print("原始查询结果:", result)
            return result
        else:
            return None

if __name__ == "__main__":
    m = Monitor()
    print(m.target())
    print(m.getReceiveTime())
