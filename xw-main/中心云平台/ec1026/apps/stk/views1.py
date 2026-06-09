from django.http import JsonResponse
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
import requests
import pymysql
import os
import numpy as np
import time
import scipy.spatial.distance as ssd
from scipy.cluster.hierarchy import linkage, fcluster
from sklearn.cluster import KMeans
from collections import Counter
class STK():
    try:
        _db = settings.DATABASES['default']
        db_config = {
            'host': _db['HOST'],
            'port': _db['PORT'],
            'user': _db['USER'],
            'password': _db['PASSWORD'],
            'database': _db['NAME'],
            'charset': 'utf8'
        }
    except Exception:
        db_config = {
            'host': "10.112.130.111",
            'port': 3306,
            'user': "root",
            'password': "123456",
            'database': "ec-dashboard-db",
            'charset': 'utf8'
        }

    def getcontent(slef, name):
        db = pymysql.connect(**STK.db_config)
        cursor = db.cursor()
        sql = 'select * from ' + name + ';'
        cursor.execute(sql)
        usercontent = cursor.fetchall()
        db.close()
        return usercontent
    def Time_to_Index(self):
        hour = int(time.strftime("%H", time.localtime()))
        minute = int(time.strftime("%M", time.localtime()))

        return int((hour * 60 + minute) / 180) % 100

    # 将三元的坐标数据归一化
    def normalize(self, data):
        # 获取坐标
        # data的坐标转化为数字
        coordinates = [(x, y, z) for _, x, y, z in data]
        # 将坐标转转化为数字
        coordinates = [(float(x), float(y), float(z)) for x, y, z in coordinates]
        # 找到每个维度的最大值和最小值
        x_max = max(coordinates, key=lambda x: x[0])[0]
        x_min = min(coordinates, key=lambda x: x[0])[0]
        y_max = max(coordinates, key=lambda x: x[1])[1]
        y_min = min(coordinates, key=lambda x: x[1])[1]
        z_max = max(coordinates, key=lambda x: x[2])[2]
        z_min = min(coordinates, key=lambda x: x[2])[2]

        # 归一化数据
        normalized_data = []
        for x, y, z in coordinates:
            normalized_x = (x - x_min) / (x_max - x_min)
            normalized_y = (y - y_min) / (y_max - y_min)
            normalized_z = (z - z_min) / (z_max - z_min)
            normalized_data.append((normalized_x, normalized_y, normalized_z))
        return normalized_data

    def get_data(self, name):
        data = self.getcontent(name)
        data = self.normalize(data)
        return data
    def get_cluster_labels(self, data):
        distance_matrix = ssd.squareform(ssd.pdist(data, metric='euclidean'))
        # 使用相似系数法构建树状结构
        linkage_matrix = linkage(distance_matrix, method='average')
        # 设置不同的阈值 alpha，根据需要修改这些值
        alphas = [0.1, 0.2, 0.3, 0.4, 0.5, 1.0, 1.2]
        # 根据不同的阈值获取不同的聚类结果
        cluster_labels = fcluster(linkage_matrix, t=alphas[1], criterion='distance')
        return
    def Kmeans(self, data, n_clusters):
        # 使用K均值聚类
        kmeans = KMeans(n_clusters=n_clusters)
        kmeans.fit(data)

        # 获取聚类中心和聚类标签
        cluster_centers = kmeans.cluster_centers_
        cluster_labels = kmeans.labels_

        return cluster_labels

t = STK()
Nodes = ["node1", "node2", "node3", "node4", "node5", "node6", "node7", "node8", "node9", "node10"]
Nodes_data = {}
for node in Nodes:
    Nodes_data[node] = t.get_data(node)

class Cluster(APIView):

    def get(self, request):
        # 从字典树中获取当前时间的数据，组成一个(10 * 3)列表
        data = []
        for node in Nodes:
            data.append(list(Nodes_data[node][t.Time_to_Index()]))

        # 转化为numpy数组
        data = np.array(data)
        data = data[3:]
        first_cluster = t.Kmeans(data, 2)
        # 两个列表和合并
        second_cluster = [0, 0, 0] + [i + 1 for i in first_cluster]
        # print(second_cluster)
        # 写个字典，对应second_cluster的值
        element_counts = Counter(second_cluster)

        # 找到最小频次
        min_frequency = min(element_counts.values())
        if min_frequency < 3:
            second_cluster = [0, 0, 0, 1, 1, 2, 2, 1, 1, 2]

        cluster_dict = {}
        for i in range(len(Nodes)):
            cluster_dict[Nodes[i]] = second_cluster[i] + 1

        # CustomObjectsApi  list_cluster_custom_object
        apiserver_client = settings.APISERVER_CLIENT
        #查询节点列表
        v1 = apiserver_client.CoreV1Api()
        # 节点列表 只展示边缘节点
        ret = v1.list_node(watch=False,label_selector='node-role.kubernetes.io/edge')
        inf = {}
        for item in ret.to_dict().get('items'):

            inf[item.get('status').get('addresses').pop(0).get('address')] = cluster_dict[item.get('metadata').get('name')]
            # temp = {
            #     'name': item.get('metadata').get('name'),
            #     'ip': item.get('status').get('addresses').pop(0).get('address'),
            # }

        return Response(inf, status=status.HTTP_200_OK)


class Forward(APIView):

    def post(self, request,ip,port):
        # 设置要转发到的目标 IP 地址和端口
        target_ip = ip
        target_port = port

        # 获取来自客户端的请求数据
        request_data = request.POST  # 也可以使用 request.body 来获取原始数据

        # 构建目标 URL
        target_url = f'http://{target_ip}:{target_port}/'

        # 转发请求到目标服务器
        response = requests.post(target_url, data=request_data)

        # 返回目标服务器的响应
        return JsonResponse({'response': response.text}, status=response.status_code)
