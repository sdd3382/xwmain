"""
推理调度视图

核心流程：
  前端上传图片 + 权重 → Python 后端调 Java 获取调度决策 → 转发图片到边缘节点 → 返回结果

所有与 Java 后端 (zkserver) 和边缘节点的通信都由 Python 后端代理完成，
前端不再直连 Java 或边缘节点。
"""

import os
import requests
import logging
import json
import base64
from . import task_queue

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.permissions import AllowAny

logger = logging.getLogger('django')


def _zkserver_base_url():
    """获取 Java 后端 (zkserver) 基础 URL，支持环境变量覆盖"""
    env = os.environ.get('ZKSERVER_BASE_URL', '').strip()
    if env:
        return env.rstrip('/')
    return 'http://10.112.130.111:8081'


class InferenceWeightView(APIView):
    """
    权重计算代理

    前端传入策略选择 {a, b, c, d}（0 或 1），代理到 Java /weight/ 接口，
    返回 AHP 算法计算出的权重值。
    """

    def post(self, request):
        a = request.data.get('a')
        b = request.data.get('b')
        c = request.data.get('c')
        d = request.data.get('d')

        if any(v is None for v in [a, b, c, d]):
            return Response({'detail': '参数 a, b, c, d 必传'}, status=status.HTTP_400_BAD_REQUEST)

        payload = {'a': str(a), 'b': str(b), 'c': str(c), 'd': str(d)}

        try:
            resp = requests.post(f'{_zkserver_base_url()}/weight/', json=payload, timeout=10)
            resp.raise_for_status()
            return Response(resp.json(), status=status.HTTP_200_OK)
        except requests.RequestException as e:
            logger.error(f'调用 Java /weight/ 失败: {e}')
            return Response({'detail': f'调度服务请求失败: {e}'}, status=status.HTTP_502_BAD_GATEWAY)


class InferenceDispatchView(APIView):
    """
    推理调度 + 执行（同步模式）

    完整流程：
    1. 接收前端上传的图片文件和权重参数
    2. 调用 Java 后端 /offload/ 获取调度决策（目标节点）
    3. 将图片二进制转发到目标边缘节点的 /api/stream/predict
    4. 将推理结果（base64 图片）返回前端
    """
    parser_classes = [MultiPartParser, FormParser]
    authentication_classes = ()
    permission_classes = ()

    def post(self, request):
        image_file = request.FILES.get('image')
        if not image_file:
            return Response({'detail': '请上传图片文件 (字段名: image)'}, status=status.HTTP_400_BAD_REQUEST)

        a = request.data.get('a', '0')
        b = request.data.get('b', '0')
        c = request.data.get('c', '0')
        d = request.data.get('d', '0')
        size = request.data.get('size', str(image_file.size))
        # 获取目标节点参数
        destination = request.data.get('destination')

        # ---- 1) 调用原生调度器 ----
        decision = task_queue.scheduler.make_decision(a, b, c, d, destination)
        node_name = decision.get('nodeName', '')
        node_ip = decision.get('nodeIp', '')
        ai_predict_url = f"http://{node_ip}:30094/api/stream/predict"

        if not node_name or node_ip == 'unknown':
            return Response({'detail': '调度服务未返回可用的推理节点'}, status=status.HTTP_502_BAD_GATEWAY)

        # 模拟假排队文件 (用于更新时延计数)
        dummy_task_id = "sync_dummy_" + os.urandom(4).hex()
        node_queue_dir = os.path.join(task_queue.QUEUE_BASE_DIR, node_name)
        os.makedirs(node_queue_dir, exist_ok=True)
        dummy_path = os.path.join(node_queue_dir, f"{dummy_task_id}.json")
        with open(dummy_path, 'w') as df:
            json.dump({'dummy': True}, df)

        # ---- 2) 将图片转发到边缘节点 /api/stream/predict ----
        image_binary = image_file.read()

        try:
            predict_resp = requests.post(
                ai_predict_url,
                data=image_binary,
                headers={'Content-Type': 'application/octet-stream'},
                timeout=60
            )
            predict_resp.raise_for_status()
            predict_data = predict_resp.json()
        except requests.RequestException as e:
            if os.path.exists(dummy_path):
                os.remove(dummy_path)
            return Response({
                'detail': f'边缘节点推理请求失败: {e}',
                'nodeName': node_name,
                'nodeIp': node_ip,
            }, status=status.HTTP_502_BAD_GATEWAY)

        # ---- 3) 清理假排队文件释放时延并返回结果 ----
        if os.path.exists(dummy_path):
            os.remove(dummy_path)

        result_value = predict_data.get('value', '')

        return Response({
            'nodeName': node_name,
            'nodeIp': node_ip,
            'result': result_value,
            'taskSizeBytes': size,
            'decision_log': decision
        }, status=status.HTTP_200_OK)


class InferenceQueueView(APIView):
    """
    异步提交接口：图片存入队列，立即返回 taskId
    """
    parser_classes = [MultiPartParser, FormParser]
    authentication_classes = ()
    permission_classes = ()

    def post(self, request):
        image_file = request.FILES.get('image')
        if not image_file:
            return Response({'detail': '请上传图片文件 (字段名: image)'},
                            status=status.HTTP_400_BAD_REQUEST)

        # 获取权重参数
        a = request.data.get('a', '0')
        b = request.data.get('b', '0')
        c = request.data.get('c', '0')
        d = request.data.get('d', '0')
        # 获取目标节点参数
        destination = request.data.get('destination')
        # 获取源节点参数
        source = request.data.get('source')

        # 入队并获取唯一任务 ID
        task_id = task_queue.add_to_queue(image_file, a, b, c, d, destination, source)

        return Response({
            'taskId': task_id,
            'status': 'queueing',
            'detail': '任务已进入队列，请稍后查询结果'
        }, status=status.HTTP_202_ACCEPTED)


class ResultSaveView(APIView):
    """
    用于接收协同调度最后一步转发过来的结果图片（验证目的节点存图功能）。
    测试时将目标节点设置为 dep-center，该接口将被调用。
    """
    def post(self, request):
        try:
            task_id = request.data.get('task_id', 'unknown')
            source_node = request.data.get('source_node', 'unknown')
            base64_image = request.data.get('result', '')
            
            if not base64_image:
                return Response({'error': 'No image data provided'}, status=400)
                
            # 去除前缀
            if ',' in base64_image:
                base64_image = base64_image.split(',')[1]
                
            img_data = base64.b64decode(base64_image)
            
            save_dir = os.path.join(settings.BASE_DIR, 'uploads', 'destination_saved_results')
            os.makedirs(save_dir, exist_ok=True)
            
            filename = f"task_{task_id}_from_{source_node}.jpg"
            filepath = os.path.join(save_dir, filename)
            
            with open(filepath, 'wb') as f:
                f.write(img_data)
                
            print(f"[Success] Successfully saved forwarded result to: {filepath}")
            return Response({'status': 'ok', 'msg': f'Saved to {filepath}'})
        except Exception as e:
            print(f"[Error] Failed to save result: {e}")
            return Response({'error': str(e)}, status=500)


class InferenceResultView(APIView):
    """
    结果查询接口：根据 taskId 获取推理结果
    """
    def get(self, request, task_id):
        # 结果已生成
        result_path = os.path.join(task_queue.RESULT_DIR, f"{task_id}.json")
        if os.path.exists(result_path):
            with open(result_path, 'r') as rf:
                result_data = json.load(rf)
            return Response(result_data, status=status.HTTP_200_OK)
        
        # 结果尚未生成（寻找各个节点的排队文件夹）
        is_queuing = False
        if os.path.exists(task_queue.QUEUE_BASE_DIR):
            for node_name in os.listdir(task_queue.QUEUE_BASE_DIR):
                node_dir = os.path.join(task_queue.QUEUE_BASE_DIR, node_name)
                if os.path.isdir(node_dir):
                    queue_path = os.path.join(node_dir, f"{task_id}.json")
                    if os.path.exists(queue_path):
                        is_queuing = True
                        break

        if is_queuing:
            return Response({
                'status': 'processing',
                'detail': '任务正在排队处理中...'
            }, status=status.HTTP_200_OK)
            
        return Response({'detail': '未找到该任务ID'}, status=status.HTTP_404_NOT_FOUND)


class TopologyView(APIView):
    """
    网络拓扑 API
    - GET:  返回当前 topology.json 的内容
    - POST: 接收新的拓扑数据并写入 topology.json（动态更新）
    """

    permission_classes = [AllowAny]

    def _get_topo_path(self):
        from django.conf import settings
        return os.path.join(settings.BASE_DIR, 'topology.json')

    def get(self, request):
        topo_path = self._get_topo_path()
        try:
            with open(topo_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return Response(data, status=status.HTTP_200_OK)
        except Exception as e:
            logger.error(f"读取 topology.json 失败: {e}")
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def post(self, request):
        """
        接收拓扑数据并更新 topology.json

        请求体格式（与 topology.json 结构一致）：
        {
          "topo": {
            "nodes": [
              {"id": 1, "name": "dep-center", "ip": "10.112.130.111"},
              {"id": 2, "name": "dep-edge1", "ip": "10.112.143.184"},
              ...
            ],
            "links": [
              {"srcId": 1, "dstId": 2, "direction": "single", "delay": 10.05, ...},
              ...
            ]
          },
          "timeStamp": 1716200000
        }
        """
        topo_path = self._get_topo_path()
        new_data = request.data

        # 基本校验
        if not new_data or 'topo' not in new_data:
            return Response(
                {'detail': '请求体必须包含 "topo" 字段，内含 nodes 和 links'},
                status=status.HTTP_400_BAD_REQUEST
            )

        topo = new_data['topo']
        if 'nodes' not in topo or 'links' not in topo:
            return Response(
                {'detail': '"topo" 字段必须包含 "nodes" 和 "links"'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 补充时间戳
        import time
        if 'timeStamp' not in new_data:
            new_data['timeStamp'] = int(time.time())

        # 智能映射：尝试通过甲方传来的 IP 地址，将其"篡改"为真实的 k8s 节点名称
        from django.conf import settings
        try:
            apiserver_client = settings.APISERVER_CLIENT
            k8s_core = apiserver_client.CoreV1Api()
            node_list = k8s_core.list_node().items
            ip_to_name = {}
            for node in node_list:
                for addr in node.status.addresses:
                    if addr.type == 'InternalIP':
                        ip_to_name[addr.address] = node.metadata.name
                        break
            
            for idx, topo_node in enumerate(topo['nodes']):
                ip = topo_node.get('ip')
                if ip and ip in ip_to_name:
                    topo['nodes'][idx]['name'] = ip_to_name[ip]  # 强制覆盖为真正的 k8s 名字
        except Exception as e:
            logger.warning(f"智能映射K8s节点名称时遇到异常: {e}")

        try:
            with open(topo_path, 'w', encoding='utf-8') as f:
                json.dump(new_data, f, ensure_ascii=False, indent=2)
            logger.info(f"topology.json 已更新, nodes={len(topo['nodes'])}, links={len(topo['links'])}")
            return Response({'success': True, 'detail': '拓扑更新成功'}, status=status.HTTP_200_OK)
        except Exception as e:
            logger.error(f"写入 topology.json 失败: {e}")
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
