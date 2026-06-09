from django.contrib.auth import get_user_model
from django.test import TestCase, Client


# Create your tests here.

class ServiceTest(TestCase):
    username = "xdyamaz"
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

    # 创建svc
    def _service_create(self):
        with open("./crds/service-test.yaml", 'r') as f:
            declare = f.read()
        res = Client().post(
            path="/service/service/",
            data={
                'declare': declare
            },
            content_type="application/json",
            HTTP_AUTHORIZATION="Bearer  " + self.token
        )
        self.assertEqual(res.status_code, 200)
        self.assertNotEqual(res.data['metadata']['name'], None)

    # 删除svc
    def _service_delete(self):
        res = Client().delete(
            path="/service/service/",
            data={
                'service_name': "kube-node-service"
            },
            content_type="application/json",
            HTTP_AUTHORIZATION="Bearer  " + self.token
        )
        print(res.data)
        self.assertEqual(res.status_code, 200)

    #查看svc-全部svc
    def _get_serviceList(self):
        res = Client().get(
            path="/service/service/",
            HTTP_AUTHORIZATION="Bearer  " + self.token
        )
        self.assertEqual(res.status_code, 200)
        self.assertNotEqual(len(res.data), 0)

    # 查看svc-命名空间下的svc
    def _get_serviceNamespacedList(self):
        namespace = "default"
        res = Client().get(
            path=f"/service/service/{namespace}/",
            HTTP_AUTHORIZATION="Bearer  " + self.token
        )
        self.assertEqual(res.status_code, 200)
        self.assertNotEqual(len(res.data), 0)

    # 查看svc-某个具体的svc
    def _get_serviceItem(self):
        namespace = "default"
        name = "kubernetes"
        res = Client().get(
            path=f"/service/service/{namespace}/{name}/",
            HTTP_AUTHORIZATION="Bearer  " + self.token
        )
        self.assertEqual(res.status_code, 200)
        self.assertNotEqual(res.data['metadata']['name'], None)


    def test(self):
        self._gettoken()
        #self._service_create()
        #self._service_delete()
        self._get_serviceList()
        self._get_serviceNamespacedList()
        self._get_serviceItem()
