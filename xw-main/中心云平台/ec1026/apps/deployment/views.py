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

class DeploymentView(APIView):

    #创建deployment
    def post(self, request):
        # yaml形式
        declare = request.data.get("declare")
        namespace = request.data.get("namespace", "default")
        if not declare:
            return Response({'detail': "参数缺失"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            deploymentyaml = yaml.safe_load(declare)
        except ScannerError as e:
            return Response({'detail': str(e.problem_mark)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        # AppsV1Api	create_namespaced_deployment
        apiserver_client = settings.APISERVER_CLIENT
        v1 = apiserver_client.AppsV1Api()
        try:
            ret = v1.create_namespaced_deployment(
                namespace=namespace,
                body=deploymentyaml
            )
        except ApiException as e:
            return Response({"detail": e.body}, e.status)
        return Response(ret.to_dict(), status=status.HTTP_200_OK)

    #删除deployment
    def delete(self, request):
        deployment_name = request.data.get("deployment_name")
        namespace = request.data.get("namespace", "default")
        if not deployment_name:
            return Response({'detail': "参数缺失"}, status=status.HTTP_400_BAD_REQUEST)
        # AppsV1Api	 delete_namespaced_deployment
        apiserver_client = settings.APISERVER_CLIENT
        v1 = apiserver_client.AppsV1Api()
        try:
            ret = v1.delete_namespaced_deployment(
                namespace=namespace,
                name=deployment_name
            )
        except ApiException as e:
            return Response({"detail": e.body}, e.status)
        return Response(ret.to_dict(), status=status.HTTP_200_OK)

    #查看deployment列表信息
    def get(self, request):
        #AppsV1Api	list_deployment_for_all_namespaces
        apiserver_client = settings.APISERVER_CLIENT
        v1 = apiserver_client.AppsV1Api()
        ret = v1.list_deployment_for_all_namespaces()
        deploymentinf = []
        for item in ret.to_dict().get('items'):
            replicasStatus = ""
            if item.get('status').get('ready_replicas') == item.get('status').get('replicas'):
                replicasStatus = "Ready"
            elif item.get('status').get('ready_replicas') == 0 :
                replicasStatus = "NotReady"
            else:
                replicasStatus = "Partially ready"

            temp = {
                'name': item.get('metadata').get('name'),
                'id': item.get('metadata').get('uid'),
                'replicas': item.get('status').get('replicas'),
                'readyReplicas': item.get('status').get('ready_replicas'),
                'creationTimestamp': item.get('metadata').get('creation_timestamp'),
                'age': str(datetime.now(tz=pytz.UTC)-item.get('metadata').get('creation_timestamp')),
                'replicasStatus': replicasStatus,
                'resourceVersion':item.get('metadata').get('resource_version'),
                'nameSpace':item.get("metadata").get('namespace')
            }
            deploymentinf.append(temp)
        return Response(deploymentinf, status=status.HTTP_200_OK)
        # return Response(ret.to_dict().get('items'), status=status.HTTP_200_OK)

class deploymentSearch(APIView):
    # name查询/分页查询
    def post(self, request):
        namespace = request.data.get("namespace")
        page = request.data.get("page")
        number = request.data.get("number")
        apiserver_client = settings.APISERVER_CLIENT
        v1 = apiserver_client.AppsV1Api()
        if namespace :
            ret = v1.list_namespaced_deployment(
                namespace=namespace
            )
            deploymentinf = []
            for item in ret.to_dict().get('items'):
                replicasStatus = ""
                if item.get('status').get('ready_replicas') == item.get('status').get('replicas'):
                    replicasStatus = "Ready"
                elif item.get('status').get('ready_replicas') == 0:
                    replicasStatus = "NotReady"
                else:
                    replicasStatus = "Partially ready"

                temp = {
                    'name': item.get('metadata').get('name'),
                    'id': item.get('metadata').get('uid'),
                    'replicas': item.get('status').get('replicas'),
                    'readyReplicas': item.get('status').get('ready_replicas'),
                    'creationTimestamp': item.get('metadata').get('creation_timestamp'),
                    'age': str(datetime.now(tz=pytz.UTC) - item.get('metadata').get('creation_timestamp')),
                    'replicasStatus': replicasStatus,
                    'resourceVersion': item.get('metadata').get('resource_version'),
                    'nameSpace': item.get("metadata").get('namespace')
                }
                deploymentinf.append(temp)
            return Response(deploymentinf, status=status.HTTP_200_OK)
        else:
            # 查看所有的Pod
            ret = v1.list_deployment_for_all_namespaces()
            deploymentinf = []
            for item in ret.to_dict().get('items'):
                replicasStatus = ""
                if item.get('status').get('ready_replicas') == item.get('status').get('replicas'):
                    replicasStatus = "Ready"
                elif item.get('status').get('ready_replicas') == 0:
                    replicasStatus = "NotReady"
                else:
                    replicasStatus = "Partially ready"

                temp = {
                    'name': item.get('metadata').get('name'),
                    'id': item.get('metadata').get('uid'),
                    'replicas': item.get('status').get('replicas'),
                    'readyReplicas': item.get('status').get('ready_replicas'),
                    'creationTimestamp': item.get('metadata').get('creation_timestamp'),
                    'age': str(datetime.now(tz=pytz.UTC) - item.get('metadata').get('creation_timestamp')),
                    'replicasStatus': replicasStatus,
                    'resourceVersion': item.get('metadata').get('resource_version'),
                    'nameSpace': item.get("metadata").get('namespace')
                }
                deploymentinf.append(temp)
            return Response(deploymentinf[(page-1)*number:min(page*number,len(deploymentinf))], status=status.HTTP_200_OK)