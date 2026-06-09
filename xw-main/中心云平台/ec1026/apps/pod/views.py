import json

from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
import yaml
from yaml.scanner import ScannerError
from kubernetes.client.exceptions import ApiException
from datetime import datetime
import pytz
# Create your views here.

class PodView(APIView):

    # 创建Pod
    def post(self, request):
        # yaml形式
        declare = request.data.get("declare")
        namespace = request.data.get("namespace", "default")
        if not declare:
            return Response({'detail': "参数缺失"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            podyaml = yaml.safe_load(declare)
        except ScannerError as e:
            return Response({'detail': str(e.problem_mark)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        # CoreV1Api	create_namespaced_pod
        apiserver_client = settings.APISERVER_CLIENT
        v1 = apiserver_client.CoreV1Api()
        try:
            ret = v1.create_namespaced_pod(
                namespace=namespace,
                body=podyaml
            )
        except ApiException as e:
            return Response({"detail": e.body}, e.status)
        return Response(ret.to_dict(), status=status.HTTP_200_OK)

    # 删除Pod
    def delete(self, request):
        pod_name = request.data.get("pod_name")
        namespace = request.data.get("namespace", "default")
        if not pod_name:
            return Response({'detail': "参数缺失"}, status=status.HTTP_400_BAD_REQUEST)
        # CoreV1Api	delete_namespaced_pod
        apiserver_client = settings.APISERVER_CLIENT
        v1 = apiserver_client.CoreV1Api()
        try:
            ret = v1.delete_namespaced_pod(
                namespace=namespace,
                name=pod_name
            )
        except ApiException as e:
            return Response({"detail": e.body}, e.status)
        return Response(ret.to_dict(), status=status.HTTP_200_OK)

    # 查看Pod的列表信息
    def get(self, request, namespace=None, name=None, node_name=None):
        apiserver_client = settings.APISERVER_CLIENT
        v1 = apiserver_client.CoreV1Api()
        # 查看所有的Pod
        ret = v1.list_pod_for_all_namespaces()
        podinf = []
        for item in ret.to_dict().get('items'):
            if item.get('status').get('conditions'):
                time = item.get('status').get('conditions')[0].get('last_transition_time')
                ss = item.get('status').get('conditions')[0].get('type')
                for pod in item.get('status').get('conditions'):
                    if pod.get('last_transition_time') > time :
                        time = pod.get('last_transition_time')
                        if(pod.get('status') == "False") :
                            ss = pod.get('reason')
                        else:
                            ss = pod.get('type')
                    elif pod.get('last_transition_time') == time :
                        if pod.get('type') == 'ready':
                            time = pod.get('last_transition_time')
                            if (pod.get('status') == "False"):
                                ss = pod.get('reason')
                            else:
                                ss = pod.get('type')

                temp = {
                    'name': item.get('metadata').get('name'),
                    'id': item.get('metadata').get('uid'),
                    'namespcae':item.get('metadata').get('namespace'),
                    "resourceVersion": item.get('metadata').get('resource_version'),
                    'node': item.get('spec').get('node_name'),
                    'hostIp':item.get('status').get('host_ip'),
                    'podIp': item.get('status').get('pod_ip'),
                    'status': ss,
                    'creationTimestamp': item.get('metadata').get('creation_timestamp'),
                    'runningTime': str(datetime.now(tz=pytz.UTC)-item.get('metadata').get('creation_timestamp'))
                }
                podinf.append(temp)
        return Response(podinf, status=status.HTTP_200_OK)
        # return Response(ret.to_dict().get('items'), status=status.HTTP_200_OK)


class podSearch(APIView):
    # name查询/分页查询
    def post(self, request):
        namespace = request.data.get("namespace")
        page = request.data.get("page")
        number = request.data.get("number")
        apiserver_client = settings.APISERVER_CLIENT
        v1 = apiserver_client.CoreV1Api()
        if namespace :
            #查看单个pod
            ret = v1.list_namespaced_pod(
                namespace=namespace
            )
            podinf = []
            for item in ret.to_dict().get('items'):

                if item.get('status').get('conditions'):
                    json_data = json.dumps(item, default=str, indent=2, ensure_ascii=False)
                    with open('test.txt', 'w') as f:
                        f.write(json_data)

                    time = item.get('status').get('conditions')[0].get('last_transition_time')
                    ss = item.get('status').get('conditions')[0].get('type')
                    for pod in item.get('status').get('conditions'):
                        if pod.get('last_transition_time') > time:
                            time = pod.get('last_transition_time')
                            if (pod.get('status') == "False"):
                                ss = pod.get('reason')
                            else:
                                ss = pod.get('type')
                        elif pod.get('last_transition_time') == time:
                            if pod.get('type') == 'ready':
                                time = pod.get('last_transition_time')
                                if (pod.get('status') == "False"):
                                    ss = pod.get('reason')
                                else:
                                    ss = pod.get('type')

                    temp = {
                        'name': item.get('metadata').get('name'),
                        'id': item.get('metadata').get('uid'),
                        'namespcae': item.get('metadata').get('namespace'),
                        "resourceVersion": item.get('metadata').get('resource_version'),
                        'node': item.get('spec').get('node_name'),
                        'hostIp': item.get('status').get('host_ip'),
                        'podIp': item.get('status').get('pod_ip'),
                        'status': ss,
                        'creationTimestamp': item.get('metadata').get('creation_timestamp'),
                        'runningTime': str(datetime.now(tz=pytz.UTC) - item.get('metadata').get('creation_timestamp'))
                    }
                    podinf.append(temp)
            return Response(podinf, status=status.HTTP_200_OK)
        else:
            # 查看所有的Pod
            ret = v1.list_pod_for_all_namespaces()
            podinf = []
            for item in ret.to_dict().get('items'):

                if item.get('status').get('conditions'):
                    json_data = json.dumps(item, default=str, indent=2, ensure_ascii=False)
                    with open('test.txt', 'w') as f:
                        f.write(json_data)

                    time = item.get('status').get('conditions')[0].get('last_transition_time')
                    ss = item.get('status').get('conditions')[0].get('type')
                    for pod in item.get('status').get('conditions'):
                        if pod.get('last_transition_time') > time :
                            time = pod.get('last_transition_time')
                            if(pod.get('status') == "False") :
                                ss = pod.get('reason')
                            else:
                                ss = pod.get('type')
                        elif pod.get('last_transition_time') == time :
                            if pod.get('type') == 'ready':
                                time = pod.get('last_transition_time')
                                if (pod.get('status') == "False"):
                                    ss = pod.get('reason')
                                else:
                                    ss = pod.get('type')

                    temp = {
                        'name': item.get('metadata').get('name'),
                        'id': item.get('metadata').get('uid'),
                        'namespcae': item.get('metadata').get('namespace'),
                        "resourceVersion": item.get('metadata').get('resource_version'),
                        'node': item.get('spec').get('node_name'),
                        'hostIp': item.get('status').get('host_ip'),
                        'podIp': item.get('status').get('pod_ip'),
                        'status': ss,
                        'creationTimestamp': item.get('metadata').get('creation_timestamp'),
                        'runningTime': str(datetime.now(tz=pytz.UTC) - item.get('metadata').get('creation_timestamp'))
                    }
                    podinf.append(temp)
            return Response(podinf[(page-1)*number:min(page*number,len(podinf))], status=status.HTTP_200_OK)


import json

class DateEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, datetime):
            return obj.strftime("%Y-%m-%d %H:%M:%S")
        else:
            return json.JSONEncoder.default(self, obj)


class PodContainerView(APIView):
    def get(self, request, namespace=None, name=None, node_name=None):
        apiserver_client = settings.APISERVER_CLIENT
        v1 = apiserver_client.CoreV1Api()
        # CoreV1Api	list_pod_for_all_namespaces
        if namespace:
            if name:
                # 查看单个Pod
                ret = v1.read_namespaced_pod(
                    name=name,
                    namespace=namespace
                )
                return Response(ret.to_dict(), status=status.HTTP_200_OK)
            else:
                # 查看命名空间下的Pod
                ret = v1.list_namespaced_pod(
                    namespace=namespace
                )
        else:
            # 查看所有的Pod
            ret = v1.list_pod_for_all_namespaces()
            podinf = []

            ### 自主研发 下
            # for item in ret.to_dict().get('items'):
            #     if item.get('spec').get('containers'):
            #         NumberOfContainers += 1
            # if item.get('status').get('container_statuses'):
            #     ReadyOrNot.append(item.get('status').get('container_statuses').get('ready'))
            ### 自主研发 上
            podinf = []
            nowPod = 1
            ReadyOrNot = {'创建中': 0, '就绪': 0, '停止': 0}
            PodContainer = {}
            for item in ret.to_dict().get('items'):
                NumberOfContainers = len(item.get('spec').get('containers'))
                for container in range(len(item.get('spec').get('containers'))):
                    if item.get('status').get('container_statuses')[container].get('ready') == True:
                        ReadyOrNot['就绪'] += 1
                    elif item.get('status').get('container_statuses')[container].get('state').get('terminated') != None:
                        ReadyOrNot['停止'] += 1
                    else:
                        ReadyOrNot['创建中'] += 1
                if item.get('status').get('images') == None:
                    PodContainer['pod%d' % nowPod] = 0
                else:
                    PodContainer['pod%d' % nowPod] = len(item.get('status').get('images'))
                nowPod += 1
                # temp = {
                #     'ContainerNumber': str(NumberOfContainers),
                #     'Status': ReadyOrNot
                # }
            # podinf.append(ReadyOrNot)
            return Response(ReadyOrNot, status=status.HTTP_200_OK)
            # return Response(ret.to_dict().get('items'), status=status.HTTP_200_OK)


class PodInNodeView(APIView):
    def get(self, request, namespace=None, name=None, node_name=None):
        apiserver_client = settings.APISERVER_CLIENT
        v1 = apiserver_client.CoreV1Api()
        # CoreV1Api	list_pod_for_all_namespaces
        if namespace:
            if name:
                # 查看单个Pod
                ret = v1.read_namespaced_pod(
                    name=name,
                    namespace=namespace
                )
                return Response(ret.to_dict(), status=status.HTTP_200_OK)
            else:
                # 查看命名空间下的Pod
                ret = v1.list_namespaced_pod(
                    namespace=namespace
                )
        else:
            # 查看所有的Pod
            ret = v1.list_pod_for_all_namespaces()
            podinf = []

            ### 自主研发 下
            # for item in ret.to_dict().get('items'):
            #     if item.get('spec').get('containers'):
            #         NumberOfContainers += 1
            # if item.get('status').get('container_statuses'):
            #     ReadyOrNot.append(item.get('status').get('container_statuses').get('ready'))
            ### 自主研发 上
            podinf = []
            nowPod = 1
            PodInNode = {}
            for item in ret.to_dict().get('items'):
                # NumberOfContainers = len(item.get('spec').get('containers'))
                if item.get('spec').get('node_name') in PodInNode.keys():
                    PodInNode[item.get('spec').get('node_name')] += 1
                else:
                    PodInNode[item.get('spec').get('node_name')] = 1
                # temp = {
                #     'ContainerNumber': str(NumberOfContainers),
                #     'Status': ReadyOrNot
                # }
            # podinf.append(ReadyOrNot)
            return Response(PodInNode, status=status.HTTP_200_OK)
            # return Response(ret.to_dict().get('items'), status=status.HTTP_200_OK)
