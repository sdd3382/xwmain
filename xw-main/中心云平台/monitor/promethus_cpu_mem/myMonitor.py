from prometheus_client import Counter, Gauge, Summary, Histogram, start_http_server
import MonitorPromethus
import os

class myMonitor:
    def __init__(self):
        self.NodeCpuUsageGauge = Gauge('NodeCpuUsageGauge', 'NodeCpuUsageGauge', ['NodeName', "Label"])
        self.NodeMemoryUsageGauge = Gauge('NodeMemoryUsageGauge', 'NodeMemoryUsageGauge', ['NodeName', "Label"])

    def UpdateNodeCpuUsageGauge(self, NodeName, label, value):
        self.NodeCpuUsageGauge.labels(NodeName, label).set(value)

    def UpdateNodeMemoryUsageGauge(self, NodeName, label, value):
        self.NodeMemoryUsageGauge.labels(NodeName, label).set(value)

    def GetNodeMessget(self):
        nodeMessage = m1.getNodeMessage()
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

if __name__ == '__main__':
    m1 = MonitorPromethus.Monitor()

    m = myMonitor()
    start_http_server(8887)
    import time
    import requests
    apiserver = os.getenv("K8S_APISERVER", "https://10.112.130.111:6443")
    url = apiserver.rstrip("/") + "/apis/metrics.k8s.io/v1beta1/nodes"
    token = os.getenv("K8S_BEARER_TOKEN", "").strip()
    headers = {}
    if token:
        headers["Authorization"] = "Bearer " + token
    while True:
        #       更新节点的cpu使用率和内存使用率
        try:
            nodeCpuDict, nodeMemoryDict = m.GetNodeMessget()
            if nodeCpuDict == None:
                time.sleep(120)
                continue
            response = requests.get(url, headers=headers, verify=False)
            json_data = None
            if response.status_code == 200:
                json_data = response.json()
            else:
                print("Request failed with status code:", response.status_code)
            if json_data != None:
                print(json_data)
                for item in json_data["items"]:
                    node_name = item["metadata"]["name"]
                    cpu_usage = item["usage"]["cpu"]
                    memory_usage = item["usage"]["memory"]
                    print(f"Node: {node_name}, CPU Usage: {cpu_usage}, Memory Usage: {memory_usage}")
                    cpu_usage = int(cpu_usage[:len(cpu_usage) - 1]) / 1000000
                    memory_usage = int(memory_usage[:len(memory_usage) - 2]) / 1000
                    m.UpdateNodeCpuUsageGauge(node_name, 'value', cpu_usage)
                    m.UpdateNodeMemoryUsageGauge(node_name, 'value', memory_usage)

                #   更新百分比速率
                    m.UpdateNodeCpuUsageGauge(node_name, 'percent', float(cpu_usage) / float(nodeCpuDict[node_name]) / 1000)
                    m.UpdateNodeMemoryUsageGauge(node_name, 'percent', float(memory_usage) / float(nodeMemoryDict[node_name]) * 1000000)
        except Exception as e:
            print(e)
        time.sleep(120)
