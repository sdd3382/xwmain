from django.test import TestCase, Client
from django.contrib.auth import get_user_model
import json

# Create your tests here.


class DeploymentTest(TestCase):
    username = "imooc"
    password = "123"

    def setUp(self):
        print("初始化逻辑...")
        User = get_user_model()
        User.objects.create_user(
            username=self.username,
            password=self.password
        ).save()

    def _gettoken(self):
        path = "/api/token/"
        res = Client().post(
            path=path,
            data={
                'username': self.username,
                'password': self.password
            },
            content_type="application/json"
        )
        self.assertEqual(res.status_code, 200)
        token = res.data['access']
        self.assertNotEqual(token, None)
        self.token = token

    #创建deployment
    def _deployment_create(self):
        with open("./crds/nginx-deployment.yaml",'r')as f:
            declare = f.read()
        res = Client().post(
            path="/deployment/deployment/",
            data={
                'declare': declare
            },
            content_type="application/json",
            HTTP_AUTHORIZATION="Bearer  " + self.token
        )
        print(repr(declare))
        self.assertEqual(res.status_code,200)
        self.assertNotEqual(res.data['metadata']['name'], None)

    # 删除deployment
    def _deployment_delete(self):
        res = Client().delete(
            path="/deployment/deployment/",
            data={
                'deployment_name': "nginx-deployment"
            },
            content_type="application/json",
            HTTP_AUTHORIZATION="Bearer  " + self.token
        )
        # print(res.data)
        self.assertEqual(res.status_code, 200)
        # self.assertNotEqual(res.data['metadata']['name'], None)

    # 查看deployment
    def _deployment_getlist(self):
        res = Client().get(
            path="/deployment/deployment/",
            HTTP_AUTHORIZATION="Bearer  " + self.token
        )
        self.assertEqual(res.status_code, 200)
        self.assertNotEqual(len(res.data), 0)

    def test(self):
        self._gettoken()
        self._deployment_create()
        self._deployment_delete()
        # self._deployment_getlist()