from pickle import READONLY_BUFFER
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
import base64
from datetime import datetime
import pytz
import math
import pymysql
import os
# Create your views here.

class NodeView(APIView):

    # 获取节点列表/单个节点信息
    def get(self, request, name=None):
        #资源字典
        # CustomObjectsApi  list_cluster_custom_object
        apiserver_client = settings.APISERVER_CLIENT
        cus_obj_api = apiserver_client.CustomObjectsApi()
        ret = cus_obj_api.list_cluster_custom_object(
            group="metrics.k8s.io",
            version="v1beta1",
            plural="nodes"
        )
        # print(ret)
        resourceInf = {}
        for item in ret['items']:
            temp = {
                'name': item.get('metadata').get('name'),
                'cpu': item.get('usage').get('cpu'),
                'memory': item.get('usage').get('memory')
            }
            resourceInf[item.get('metadata').get('name')] = temp
        #查询节点列表
        v1 = apiserver_client.CoreV1Api()
        if name == "cloud":
            ret = v1.list_node(watch=False, label_selector='node-role.kubernetes.io/master')
            nodeinf = []
            for item in ret.to_dict().get('items'):
                category = ''
                if 'node-role.kubernetes.io/master' in item.get('metadata').get('labels'):
                    category = "cloud"
                elif 'node-role.kubernetes.io/edge' in item.get('metadata').get('labels'):
                    category = "edge"

                temp = {
                    'name': item.get('metadata').get('name'),
                    'id': item.get('metadata').get('uid'),
                    'status': item.get('status').get('conditions').pop().get('type'),
                    'ip': item.get('status').get('addresses').pop(0).get('address'),
                    'creationTimestamp': item.get('metadata').get('creation_timestamp'),
                    'runningTime': str(datetime.now(tz=pytz.UTC) - item.get('metadata').get('creation_timestamp')),
                    'resourceVersion': item.get('metadata').get('resource_version'),
                    'category': category,
                    'cpuCapacity':int("".join(
                    list(filter(str.isdigit, item.get('status').get('capacity').get('cpu'))))) * 1000,
                    'cpuUsage': math.ceil(int("".join(
                        list(filter(str.isdigit, (resourceInf.get(item.get('metadata').get('name')) or {'cpu': '0'}).get('cpu'))))) / 1000000),
                    'cpuPercent': int("".join(
                        list(filter(str.isdigit, (resourceInf.get(item.get('metadata').get('name')) or {'cpu': '0'}).get('cpu'))))) / (int("".join(
                        list(filter(str.isdigit, item.get('status').get('capacity').get('cpu'))))) * 1000000000),
                    'memoryCapacity': math.floor(int("".join(
                        list(filter(str.isdigit, item.get('status').get('capacity').get('memory'))))) / 1024),
                    'memoryUsage': math.floor(int("".join(
                        list(filter(str.isdigit, (resourceInf.get(item.get('metadata').get('name')) or {'memory': '0'}).get('memory'))))) / 1024),
                    'memoryPercent': int("".join(
                        list(filter(str.isdigit, (resourceInf.get(item.get('metadata').get('name')) or {'memory': '0'}).get('memory'))))) / int("".join(
                        list(filter(str.isdigit, item.get('status').get('capacity').get('memory'))))),
                    'labels': item.get('metadata').get('labels')
                }
                nodeinf.append(temp)
            return Response(nodeinf, status=status.HTTP_200_OK)
            # return Response(ret.to_dict().get('items'), status=status.HTTP_200_OK)

        else:
            # 节点列表 只展示边缘节点
            ret = v1.list_node(watch=False,label_selector='node-role.kubernetes.io/edge')
            # return Response(ret.to_dict().get('items'), status=status.HTTP_200_OK)
            nodeinf = []
            for item in ret.to_dict().get('items') :
                category = ''
                if 'node-role.kubernetes.io/master' in item.get('metadata').get('labels'):
                    category = "cloud"
                elif 'node-role.kubernetes.io/edge' in item.get('metadata').get('labels'):
                    category = "edge"

                temp ={
                    'name' : item.get('metadata').get('name'),
                    'id' : item.get('metadata').get('uid'),
                    'status' : item.get('status').get('conditions').pop().get('type'),
                    'ip' : item.get('status').get('addresses').pop(0).get('address'),
                    'creationTimestamp' : item.get('metadata').get('creation_timestamp'),
                    'runningTime': str(datetime.now(tz=pytz.UTC) - item.get('metadata').get('creation_timestamp')),
                    'resourceVersion' : item.get('metadata').get('resource_version'),
                    'category': category,
                    'cpuCapacity': int("".join(
                        list(filter(str.isdigit, item.get('status').get('capacity').get('cpu'))))) * 1000,
                    'cpuUsage': math.ceil(int("".join(
                        list(filter(str.isdigit, (resourceInf.get(item.get('metadata').get('name')) or {'cpu': '0'}).get('cpu'))))) / 1000000),
                    'cpuPercent': int("".join(
                        list(filter(str.isdigit, (resourceInf.get(item.get('metadata').get('name')) or {'cpu': '0'}).get('cpu'))))) / (
                                              int("".join(
                                                  list(filter(str.isdigit, item.get('status').get('capacity').get(
                                                      'cpu'))))) * 1000000000),
                    'memoryCapacity': math.floor(int("".join(
                        list(filter(str.isdigit, item.get('status').get('capacity').get('memory'))))) / 1024),
                    'memoryUsage': math.floor(int("".join(
                        list(filter(str.isdigit, (resourceInf.get(item.get('metadata').get('name')) or {'memory': '0'}).get('memory'))))) / 1024),
                    'memoryPercent': int("".join(
                        list(filter(str.isdigit, (resourceInf.get(item.get('metadata').get('name')) or {'memory': '0'}).get('memory'))))) / int("".join(
                        list(filter(str.isdigit, item.get('status').get('capacity').get('memory'))))),
                    'labels' : item.get('metadata').get('labels')
                }
                nodeinf.append(temp)
            return Response(nodeinf, status=status.HTTP_200_OK)


class NodeJoinView(APIView):

    # 获取边缘节点纳管的Token
    def get(self, request):
        # CoreV1Api	read_namespaced_secret
        apiserver_client = settings.APISERVER_CLIENT
        v1 = apiserver_client.CoreV1Api()
        ret = v1.read_namespaced_secret(
            name="tokensecret",
            namespace="kubeedge"
        )
        tokendata = ret.data['tokendata']
        token = base64.b64decode(tokendata)
        return Response({
            'detail': token
        }, status=status.HTTP_200_OK)


class NodeLabelView(APIView):

    # 添加/更新label
    def put(self, request):

        label_key = request.data.get("label_key")
        label_value = request.data.get("label_value")
        node_name = request.data.get("node_name")

        if not (label_key and node_name):
            return Response({'detail': "参数缺失"}, status=status.HTTP_400_BAD_REQUEST)

        # CoreV1Api	replace_node
        apiserver_client = settings.APISERVER_CLIENT
        v1 = apiserver_client.CoreV1Api()
        body = v1.read_node(name=node_name)
        labels = body.metadata.labels
        labels[label_key] = label_value
        ret = v1.replace_node(
            name=node_name,
            body=body
        )
        return Response(ret.to_dict(), status=status.HTTP_200_OK)

    # 删除label
    def delete(self, request):
        label_key = request.data.get("label_key")
        node_name = request.data.get("node_name")
        if not (label_key and node_name):
            return Response({'detail': "参数缺失"}, status=status.HTTP_400_BAD_REQUEST)
        # CoreV1Api	replace_node
        apiserver_client = settings.APISERVER_CLIENT
        v1 = apiserver_client.CoreV1Api()
        body = v1.read_node(name=node_name)
        labels = body.metadata.labels
        if labels.__contains__(label_key):
            del labels[label_key]
            ret = v1.replace_node(
                name=node_name,
                body=body
            )
            return Response(ret.to_dict(), status=status.HTTP_200_OK)
        else:
            return Response({'detail': "该label不存在"}, status=status.HTTP_400_BAD_REQUEST)


class NodeSearch(APIView):
    # 查询节点/分页查询
    def post(self, request, name=None):
        name = request.data.get("name")
        page = request.data.get("page")
        number = request.data.get("number")

        apiserver_client = settings.APISERVER_CLIENT
        cus_obj_api = apiserver_client.CustomObjectsApi()
        ret = cus_obj_api.list_cluster_custom_object(
            group="metrics.k8s.io",
            version="v1beta1",
            plural="nodes"
        )
        resourceInf = {}
        for item in ret['items']:
            temp = {
                'name': item.get('metadata').get('name'),
                'cpu': item.get('usage').get('cpu'),
                'memory': item.get('usage').get('memory')
            }
            resourceInf[item.get('metadata').get('name')] = temp

        v1 = apiserver_client.CoreV1Api()
        if name :
             # 单个节点
             try:
                 ret = v1.read_node(name=name).to_dict()
                 if( ret.get('status').get('conditions').pop().get('status') == 'True'):
                    ready='Ready'
                 else:
                    ready='NotReady'
                 category = ''
                 if 'node-role.kubernetes.io/master' in ret.get('metadata').get('labels'):
                     category = "cloud"
                 elif 'node-role.kubernetes.io/edge' in ret.get('metadata').get('labels'):
                     category = "edge"
                 temp = {
                     'name': ret.get('metadata').get('name'),
                     'id': ret.get('metadata').get('uid'),
                     'status': ready,
                     'ip': ret.get('status').get('addresses').pop(0).get('address'),
                     'creationTimestamp': ret.get('metadata').get('creation_timestamp'),
                     'runningTime': str(datetime.now(tz=pytz.UTC) - ret.get('metadata').get('creation_timestamp')),
                     'resourceVersion': ret.get('metadata').get('resource_version'),
                     'category': category,
                     'cpuCapacity': int("".join(
                         list(filter(str.isdigit, ret.get('status').get('capacity').get('cpu'))))) * 1000,
                     'cpuUsage': math.ceil(int("".join(
                         list(filter(str.isdigit, (resourceInf.get(ret.get('metadata').get('name')) or {'cpu': '0'}).get('cpu'))))) / 1000000),
                     'cpuPercent': int("".join(
                         list(filter(str.isdigit, (resourceInf.get(ret.get('metadata').get('name')) or {'cpu': '0'}).get('cpu'))))) / (
                                               int("".join(
                                                   list(filter(str.isdigit, ret.get('status').get('capacity').get(
                                                       'cpu'))))) * 1000000000),
                     'memoryCapacity': math.floor(int("".join(
                         list(filter(str.isdigit, ret.get('status').get('capacity').get('memory'))))) / 1024),
                     'memoryUsage': math.floor(int("".join(
                         list(filter(str.isdigit, (resourceInf.get(ret.get('metadata').get('name')) or {'memory': '0'}).get('memory'))))) / 1024),
                     'memoryPercent': int("".join(
                         list(filter(str.isdigit, (resourceInf.get(ret.get('metadata').get('name')) or {'memory': '0'}).get('memory'))))) / int("".join(
                         list(filter(str.isdigit, ret.get('status').get('capacity').get('memory'))))),
                     'labels': ret.get('metadata').get('labels')
                 }
                 return Response(temp, status=status.HTTP_200_OK)
             except:
                 return Response([], status=status.HTTP_200_OK)
        else:
            # 节点列表
            ret = v1.list_node(watch=False)
            nodeinf = []
            for item in ret.to_dict().get('items') :
                category = ''
                if 'node-role.kubernetes.io/master' in item.get('metadata').get('labels'):
                    category = "cloud"
                elif 'node-role.kubernetes.io/edge' in item.get('metadata').get('labels'):
                    category = "edge"
                try:
                    if( item.get('status').get('conditions').pop().get('status') == 'True'):
                        ready='Ready'
                    else:
                        ready='NotReady'
                    temp ={
                        'name' : item.get('metadata').get('name'),
                        'id' : item.get('metadata').get('uid'),
                        'status' : ready,
                        'ip' : item.get('status').get('addresses').pop(0).get('address'),
                        'creationTimestamp' : item.get('metadata').get('creation_timestamp'),
                        'runningTime': str(datetime.now(tz=pytz.UTC) - item.get('metadata').get('creation_timestamp')),
                        'resourceVersion' : item.get('metadata').get('resource_version'),
                        'category': category,
                        'cpuCapacity': int("".join(
                            list(filter(str.isdigit, item.get('status').get('capacity').get('cpu'))))) * 1000,
                        'cpuUsage': math.ceil(int("".join(
                            list(filter(str.isdigit,
                                        (resourceInf.get(item.get('metadata').get('name')) or {'cpu': '0'}).get('cpu'))))) / 1000000),
                        'cpuPercent': int("".join(
                            list(filter(str.isdigit, (resourceInf.get(item.get('metadata').get('name')) or {'cpu': '0'}).get('cpu'))))) / (
                                                  int("".join(
                                                      list(filter(str.isdigit, item.get('status').get('capacity').get(
                                                          'cpu'))))) * 1000000000),
                        'memoryCapacity': math.floor(int("".join(
                            list(filter(str.isdigit, item.get('status').get('capacity').get('memory'))))) / 1024),
                        'memoryUsage': math.floor(int("".join(
                            list(filter(str.isdigit,
                                        (resourceInf.get(item.get('metadata').get('name')) or {'memory': '0'}).get('memory'))))) / 1024),
                        'memoryPercent': int("".join(
                            list(filter(str.isdigit,
                                        (resourceInf.get(item.get('metadata').get('name')) or {'memory': '0'}).get('memory'))))) / int("".join(
                            list(filter(str.isdigit, item.get('status').get('capacity').get('memory'))))),
                        'labels' : item.get('metadata').get('labels')
                    }
                except:
                    continue
                nodeinf.append(temp)
            return Response(nodeinf[(page-1)*number:min(page*number,len(nodeinf))], status=status.HTTP_200_OK)

class NodeImageView(APIView):
    # 获取节点列表/单个节点信息
    def get(self, request):
        #资源字典
        # CustomObjectsApi  list_cluster_custom_object
        apiserver_client = settings.APISERVER_CLIENT
        cus_obj_api = apiserver_client.CustomObjectsApi()
        ret = cus_obj_api.list_cluster_custom_object(
            group="metrics.k8s.io",
            version="v1beta1",
            plural="nodes"
        )
        #查询节点列表
        v1 = apiserver_client.CoreV1Api()
        # 节点列表 只展示边缘节点
        ret = v1.list_node(watch=False,label_selector='node-role.kubernetes.io/edge')
        nownode = 1
        nodeImage = {}
        for item in ret.to_dict().get('items') :
            if item.get('status').get('images')==None:
                nodeImage['node%d'%nownode] = 0
            else:
                nodeImage['node%d'%nownode] = len(item.get('status').get('images'))
            nownode += 1
        return Response(nodeImage, status=status.HTTP_200_OK)


class STK(APIView):
    def get(self, request):
        # 旧实现依赖 MySQL 中“表名=节点名”的仿真轨道数据（node1..node10），新增真实节点名会导致接口报错。
        # 计算卸载已不需要经纬度/高度，当前直接基于 K8s 真实 edge 节点列表返回，保证自动化与稳定性。

        apiserver_client = settings.APISERVER_CLIENT
        v1 = apiserver_client.CoreV1Api()
        ret = v1.list_node(watch=False, label_selector='node-role.kubernetes.io/edge')

        def _get_internal_ip(node_dict):
            for addr in node_dict.get('status', {}).get('addresses', []) or []:
                if addr.get('type') == 'InternalIP':
                    return addr.get('address')
            addrs = node_dict.get('status', {}).get('addresses', []) or []
            return addrs[0].get('address') if addrs else None

        nodeinf = []
        for item in ret.to_dict().get('items') or []:
            nodeinf.append({
                'name': item.get('metadata', {}).get('name'),
                'ip': _get_internal_ip(item),
                # 保留字段用于兼容前端表格展示（目前不再使用）
                '经度': 0,
                '维度': 0,
                '高度': 0,
            })
        return Response(nodeinf, status=status.HTTP_200_OK)
