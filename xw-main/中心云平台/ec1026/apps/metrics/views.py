from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.conf import settings
import math

# Create your views here.
class MetricsNodeView(APIView):
    #获取nodes的运行状态
    def get(self,request):
        # if not name:
        #     return Response({'detail': "参数缺失"}, status=status.HTTP_400_BAD_REQUEST)
        group = "metrics.k8s.io"
        version = "v1beta1"
        plural = "nodes"
        # CustomObjectsApi  list_cluster_custom_object
        apiserver_client = settings.APISERVER_CLIENT
        cus_obj_api = apiserver_client.CustomObjectsApi()
        ret = cus_obj_api.list_cluster_custom_object(
            group=group,
            version=version,
            plural=plural,
        )
        usagecpu = 0
        usagemem = 0
        for item in ret['items']:
            usagecpu += int("".join(list(filter(str.isdigit, item.get('usage').get('cpu')))))
            usagemem += int("".join(list(filter(str.isdigit, item.get('usage').get('memory')))))

        v1 = apiserver_client.CoreV1Api()
        ret = v1.list_node(watch=False)
        capacitycpu = 0
        capacitymem = 0
        for item in ret.to_dict().get('items'):
            capacitycpu += int("".join(list(filter(str.isdigit, item.get('status').get('capacity').get('cpu'))))) * 1000
            capacitymem += int("".join(list(filter(str.isdigit, item.get('status').get('capacity').get('memory')))))

        temp = {
            'cpuUsage': math.ceil(usagecpu / 1000000),
            'cpuCapacity':capacitycpu,
            'cpuPercent':usagecpu /(capacitycpu*1000000),
            'memoryUsage': math.floor(usagemem / 1024),
            'memoryCapacity':math.floor(capacitymem / 1024),
            'memoryPercent':usagemem / capacitymem
        }
        return Response(temp, status=status.HTTP_200_OK)


class MetricsPodView(APIView):
    #获取pods的运行状态
    def get(self,request):
        # if not (name and namespace):
        #     return Response({'detail': "参数缺失"}, status=status.HTTP_400_BAD_REQUEST)
        group = "metrics.k8s.io"
        version = "v1beta1"
        plural = "pods"

        # CustomObjectsApi	list_cluster_custom_object
        apiserver_client = settings.APISERVER_CLIENT
        cus_obj_api = apiserver_client.CustomObjectsApi()
        ret = cus_obj_api.list_cluster_custom_object(
            group=group,
            version=version,
            plural=plural,
        )
        resourceinf = []
        for item in ret['items']:
            temp = {
                'name': item.get('metadata').get('name'),
                'cpu': math.ceil(int("".join(list(filter(str.isdigit, item.get('containers')[0].get('usage').get('cpu')))))/1000000),
                'memory': math.floor(int("".join(list(filter(str.isdigit, item.get('containers')[0].get('usage').get('memory')))))/1024)
            }
            resourceinf.append(temp)
        return Response(resourceinf, status=status.HTTP_200_OK)
