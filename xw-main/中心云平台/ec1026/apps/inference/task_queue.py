import os
import json
import uuid
import time
import threading
import ipaddress
import requests
from collections import deque
from typing import Tuple, List, Dict, Optional
from django.conf import settings
from concurrent.futures import ThreadPoolExecutor

# ==========================================
# Informer 预测：历史缓冲与融合
# ==========================================
_metric_history: deque = deque(maxlen=192)


def _prediction_alpha() -> float:
    return float(getattr(settings, "PREDICTION_ALPHA", 0.6))


def _fuse_score(current: float, predicted: float, alpha: float) -> float:
    return alpha * current + (1.0 - alpha) * predicted


def _get_metric_history() -> deque:
    global _metric_history
    size = int(getattr(settings, "PREDICTION_HISTORY_SIZE", 192))
    if _metric_history.maxlen != size:
        _metric_history = deque(_metric_history, maxlen=size)
    return _metric_history


def append_metric_snapshot(max_delay: float, trans_data: float, proc_data: float) -> None:
    """写入一条集群级指标快照，供 Informer 历史序列使用。"""
    _get_metric_history().append([
        float(max_delay),
        float(trans_data),
        float(proc_data),
    ])


def build_history_for_predict() -> Optional[List[List[float]]]:
    """凑齐 SEQ_LEN 行历史；不足时用最早一条向前填充。"""
    hist = list(_get_metric_history())
    need = int(getattr(settings, "PREDICTION_HISTORY_SIZE", 192))
    if not hist:
        return None
    if len(hist) < need:
        hist = [hist[0]] * (need - len(hist)) + hist
    return hist[-need:]


def fetch_prediction(history: List[List[float]]) -> Optional[Dict[str, float]]:
    """调用 informer-service /predict；失败返回 None 以触发降级。"""
    if not getattr(settings, "PREDICTION_ENABLED", True):
        return None
    base = getattr(
        settings,
        "INFORMER_SERVICE_URL",
        f"http://{getattr(settings, 'CENTER_IP', '127.0.0.1')}:8002",
    ).rstrip("/")
    timeout = float(getattr(settings, "PREDICTION_TIMEOUT", 3))
    try:
        resp = requests.post(
            f"{base}/predict",
            json={"history": history},
            timeout=timeout,
        )
        resp.raise_for_status()
        rows = resp.json().get("prediction") or []
        if not rows:
            return None
        n = len(rows)
        max_delay = sum(float(r[0]) for r in rows) / n
        trans_data = sum(float(r[1]) for r in rows) / n
        proc_data = sum(float(r[2]) for r in rows) / n
        print(
            f"[Prediction] ok | maxDelay={max_delay:.3f} transData={trans_data:.3f} "
            f"procData={proc_data:.3f}"
        )
        return {"maxDelay": max_delay, "transData": trans_data, "procData": proc_data}
    except Exception as e:
        print(f"[Prediction] degraded to current-only metrics: {e}")
        return None

# ==========================================
# 1. 目录配置
# ==========================================
QUEUE_BASE_DIR = os.path.join(settings.BASE_DIR, 'uploads', 'inference_queue')
RESULT_DIR = os.path.join(settings.BASE_DIR, 'uploads', 'inference_results')

for d in [QUEUE_BASE_DIR, RESULT_DIR]:
    if not os.path.exists(d):
        os.makedirs(d)

# ==========================================
# 2. Dijkstra 路由算法 (基于 JSON 拓扑)
# ==========================================
def load_topology():
    """从本地 JSON 文件加载甲方拓扑数据并转换为 Dijkstra 图结构"""
    topo_path = os.path.join(settings.BASE_DIR, 'topology.json')
    if not os.path.exists(topo_path):
        # 降级方案
        return {'dep-center': {'dep-edge': 10, 'dep-edge1': 20}}
    
    try:
        with open(topo_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        nodes = {n['id']: n['name'] for n in data['topo']['nodes']}
        graph = {n['name']: {} for n in data['topo']['nodes']}
        
        for link in data['topo']['links']:
            if link['status'] != 'up':
                continue
            
            src_name = nodes.get(link['srcId'])
            dst_name = nodes.get(link['dstId'])
            delay = link['delay']
            
            if src_name and dst_name:
                graph[src_name][dst_name] = delay
                if link['direction'] == 'double':
                    graph[dst_name][src_name] = delay
        return graph
    except Exception as e:
        print(f"解析拓扑 JSON 失败: {e}")
        return {}

def dijkstra_path(graph: dict, start: str, target: str) -> Tuple[List[str], float]:
    """计算中心云到边缘节点的最短延迟路由"""
    if start not in graph or target not in graph:
        return [start, "direct", target], 0.0
        
    distances = {node: float('infinity') for node in graph}
    distances[start] = 0
    previous_nodes = {node: None for node in graph}
    nodes = list(graph.keys())
    
    while nodes:
        current_node = min(nodes, key=lambda node: distances[node])
        nodes.remove(current_node)
        if distances[current_node] == float('infinity'):
            break
        for neighbor, weight in graph[current_node].items():
            alternative_route = distances[current_node] + weight
            if alternative_route < distances[neighbor]:
                distances[neighbor] = alternative_route
                previous_nodes[neighbor] = current_node
                
    path = []
    current = target
    while current is not None:
        path.insert(0, current)
        current = previous_nodes[current]
        
    if path[0] == start:
        return path, distances[target]
    return [start, "unreachable", target], float('infinity')

def _resolve_node_ip(node_name: str) -> str:
    """Resolve a node IP by node name for result forwarding."""
    if not node_name:
        return ""

    # If caller already passes an IP literal, use it directly.
    try:
        ipaddress.ip_address(node_name)
        return node_name
    except ValueError:
        pass

    # Prefer live cluster data.
    try:
        apiserver_client = getattr(settings, "APISERVER_CLIENT", None)
        if apiserver_client:
            v1 = apiserver_client.CoreV1Api()
            node = v1.read_node(name=node_name)
            addresses = getattr(getattr(node, "status", None), "addresses", []) or []
            internal_ip = next(
                (addr.address for addr in addresses if getattr(addr, "type", "") == "InternalIP" and getattr(addr, "address", "")),
                ""
            )
            if internal_ip:
                return internal_ip
            if addresses and getattr(addresses[0], "address", ""):
                return addresses[0].address
    except Exception as e:
        print(f"[ResolveNodeIP] K8s lookup failed for '{node_name}': {e}")

    # Fallback to topology.json
    try:
        topo_path = os.path.join(settings.BASE_DIR, "topology.json")
        if os.path.exists(topo_path):
            with open(topo_path, "r", encoding="utf-8") as f:
                topo_data = json.load(f)
            for node in topo_data.get("topo", {}).get("nodes", []) or []:
                if node.get("name") == node_name and node.get("ip"):
                    return str(node["ip"])
    except Exception as e:
        print(f"[ResolveNodeIP] topology.json lookup failed for '{node_name}': {e}")

    return ""

# ==========================================
# 3. 核心调度算法 Scheduler
# ==========================================
class Scheduler:
    def __init__(self):
        try:
            self.k8s_core = settings.APISERVER_CLIENT.CoreV1Api()
            self.k8s_custom = settings.APISERVER_CLIENT.CustomObjectsApi()
        except Exception as e:
            print(f"[Scheduler] K8s Client Init Error: {e}")
            self.k8s_core = None
            self.k8s_custom = None

    def _get_active_nodes(self):
        """
        抓取在线节点的算力、能效标签与 IP，并智能识别中心节点名称。
        改动点：增加 capacity_cores 获取，用于计算负载百分比。
        """
        if not self.k8s_core:
            return "dep-center", []
            
        nodes = []
        master_node_name = "dep-center"
        try:
            node_list = self.k8s_core.list_node().items
            for node in node_list:
                labels = node.metadata.labels or {}
                # 识别 master 节点（不再跳过，center 也参与计算）
                is_master = ('node-role.kubernetes.io/master' in labels or
                             'node-role.kubernetes.io/control-plane' in labels)
                if is_master:
                    master_node_name = node.metadata.name
                    
                # 必须过滤掉不健康的节点
                is_ready = any(cond.type == 'Ready' and cond.status == 'True' for cond in node.status.conditions)
                if not is_ready:
                    continue
                
                # 获取该节点可分配的总核数，用于准确计算负载率
                capacity_cores = self._parse_cpu_value(node.status.allocatable.get('cpu', '1'))
                    
                labels = node.metadata.labels or {}
                # 通过 kubectl get nodes --show-labels 看出的字段
                compute_tier = float(labels.get('ai-compute-tier', '0'))
                power_tier_str = labels.get('ai-power-tier', '0W')
                power_tier = float(power_tier_str.replace('W', '').replace('w', ''))
                
                ip = next((addr.address for addr in node.status.addresses if addr.type == 'InternalIP'), '')
                        
                nodes.append({
                    'name': node.metadata.name,
                    'compute': compute_tier,
                    'capacity_cores': capacity_cores, # 真实核数
                    'power': power_tier,
                    'ip': ip
                })
        except Exception as e:
            print(f"[Scheduler] Node Fetch Error: {e}")
            
        return master_node_name, nodes

    def _get_queue_delay(self, node_name: str) -> int:
        """获取专属节点文件夹中的 `.json` 排队任务数量，即时延预估"""
        queue_dir = os.path.join(QUEUE_BASE_DIR, node_name)
        if not os.path.exists(queue_dir):
            return 0
        return len([name for name in os.listdir(queue_dir) if name.endswith('.json')])

    def _parse_cpu_value(self, value_str: str) -> float:
        """
        万能 CPU 单位解析器：处理 K8s 常见的 100m (毫核), 500000n (纳核), 或纯数字。
        改动原因：由于 top nodes 返回的往往是 '51m' 这种带单位的字符串，原生 float() 会报错，
        导致负载数据一直为 0，从而使调度器始终选第一个节点。
        """
        if not value_str: return 0.0
        try:
            val_str = str(value_str).lower()
            if val_str.endswith('n'):
                # 纳核 (nanocores) 转为标准核心数
                return float(val_str[:-1]) / 1e9
            if val_str.endswith('u'):
                # 微核 (microcores) 转为标准核心数
                return float(val_str[:-1]) / 1e6
            if val_str.endswith('m'):
                # 毫核 (millicores) 转为标准核心数 (1000m = 1 core)
                return float(val_str[:-1]) / 1e3
            return float(val_str)
        except:
            return 0.0

    def _get_node_loads(self) -> dict:
        """从 metrics.k8s.io 拿到实名节点的 CPU 真实使用量（绝对值核数）"""
        if not self.k8s_custom:
            return {}
            
        loads = {}
        try:
            metrics = self.k8s_custom.list_cluster_custom_object("metrics.k8s.io", "v1beta1", "nodes")
            for item in metrics.get('items', []):
                name = item['metadata']['name']
                cpu_usage_raw = item['usage']['cpu']
                # 使用解析器处理 '51m' 或 '287m'，确保数据正确被计入
                loads[name] = self._parse_cpu_value(cpu_usage_raw)
        except Exception as e:
            print(f"[Scheduler] Metrics API Fetch Error: {e}")
        return loads

    def _build_bandwidth_graph(self) -> dict:
        """
        Build a graph from topology.json where edge weight is available bandwidth.
        Lower available bandwidth implies higher network load.
        """
        topo_path = os.path.join(settings.BASE_DIR, 'topology.json')
        if not os.path.exists(topo_path):
            return {}

        try:
            with open(topo_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            nodes = {n['id']: n['name'] for n in data.get('topo', {}).get('nodes', [])}
            bw_graph = {n['name']: {} for n in data.get('topo', {}).get('nodes', [])}

            for link in data.get('topo', {}).get('links', []):
                if link.get('status') != 'up':
                    continue

                src_name = nodes.get(link.get('srcId'))
                dst_name = nodes.get(link.get('dstId'))
                try:
                    bw = float(link.get('availableBandWidth', 0) or 0)
                except Exception:
                    bw = 0.0

                if src_name and dst_name:
                    bw_graph[src_name][dst_name] = bw
                    if link.get('direction') == 'double':
                        bw_graph[dst_name][src_name] = bw

            return bw_graph
        except Exception as e:
            print(f"[Scheduler] Build bandwidth graph failed: {e}")
            return {}

    def _calculate_network_load_percents(self, source_node: str, candidate_nodes: list, delay_graph: dict) -> dict:
        """
        Convert source->candidate path bottleneck bandwidth into network load percent (0~100).
        """
        bw_graph = self._build_bandwidth_graph()
        bottleneck_bw = {}

        for n in candidate_nodes:
            node_name = n['name']
            if node_name == source_node:
                bottleneck_bw[node_name] = float('inf')
                continue

            path_nodes, _ = dijkstra_path(delay_graph, source_node, node_name)
            if not path_nodes or "unreachable" in path_nodes or "direct" in path_nodes:
                bottleneck_bw[node_name] = 0.0
                continue

            edge_bws = []
            valid_path = True
            for i in range(len(path_nodes) - 1):
                src = path_nodes[i]
                dst = path_nodes[i + 1]
                bw = float(bw_graph.get(src, {}).get(dst, 0.0) or 0.0)
                if bw <= 0:
                    valid_path = False
                    break
                edge_bws.append(bw)

            bottleneck_bw[node_name] = min(edge_bws) if (valid_path and edge_bws) else 0.0

        finite_bws = [bw for bw in bottleneck_bw.values() if bw != float('inf') and bw > 0]
        if not finite_bws:
            return {name: (0.0 if bw == float('inf') else 100.0) for name, bw in bottleneck_bw.items()}

        max_bw = max(finite_bws)
        network_loads = {}
        for name, bw in bottleneck_bw.items():
            if bw == float('inf'):
                network_loads[name] = 0.0
            elif bw <= 0:
                network_loads[name] = 100.0
            else:
                network_loads[name] = (1.0 - (bw / max_bw)) * 100.0
        return network_loads

    def _record_metric_snapshot(
        self,
        source_node: str,
        candidate_nodes: list,
        current_topo: dict,
        node_usage_percents: dict,
        node_network_load_percents: dict,
    ) -> None:
        """采集集群级快照并写入历史缓冲。"""
        delays = []
        for n in candidate_nodes:
            _, dist = dijkstra_path(current_topo, source_node, n["name"])
            q_count = self._get_queue_delay(n["name"])
            delays.append(dist + q_count * 100)
        max_delay = max(delays) if delays else 0.0
        proc_vals = list(node_usage_percents.values())
        net_vals = list(node_network_load_percents.values())
        proc_data = sum(proc_vals) / len(proc_vals) if proc_vals else 0.0
        trans_data = sum(net_vals) / len(net_vals) if net_vals else 0.0
        append_metric_snapshot(max_delay, trans_data, proc_data)

    def make_decision(self, a_str, b_str, c_str, d_str, destination=None, source=None):
        """
        多节点协同调度裁判处

        当 source 和 destination 同时指定时：
        1. 计算 source -> destination 的 Dijkstra 最短路径
        2. 将候选节点限制为路径上的在线节点
        3. 在受限集合中应用四种策略选出最佳处理节点 c
        """
        try:
            a, b, c, d = float(a_str), float(b_str), float(c_str), float(d_str)
        except:
            a, b, c, d = 0, 0, 0, 0
            
        master_node_name, active_nodes = self._get_active_nodes()
        if not active_nodes:
            center_ip = getattr(settings, 'CENTER_IP', '10.112.130.111')
            return {'nodeName': master_node_name, 'nodeIp': center_ip, 'strategy': 'Fallback',
                    'destination_node': destination, 'source_node': source or master_node_name}

        # 确定源节点（用户指定 > 默认中心云）
        source_node = source if source else master_node_name

        # ============ 路径约束：限制候选节点到 source->destination 路径 ============
        candidate_nodes = active_nodes  # 默认：全部在线节点
        current_topo = load_topology()
        
        if source and destination:
            path_nodes, path_dist = dijkstra_path(current_topo, source, destination)
            path_set = set(path_nodes)
            path_candidates = [n for n in active_nodes if n['name'] in path_set]
            if path_candidates:
                candidate_nodes = path_candidates
                print(f"[Decision] Path {source} -> {destination}: {' -> '.join(path_nodes)}")
                print(f"[Decision] Path-constrained candidates: {[n['name'] for n in candidate_nodes]}")
            else:
                print(f"[Decision] No active nodes on path {path_nodes}, falling back to all nodes")

        # 获取全局负载数据
        loads = self._get_node_loads()
        
        # 计算候选节点的实时负载百分比
        node_usage_percents = {}
        for n in candidate_nodes:
            usage = loads.get(n['name'], 0.0) # 如果 metrics 拿不到数据，则倾向于认为是空闲的
            capacity = n.get('capacity_cores', 1.0)
            
            # 计算百分比
            percent = (usage / capacity) * 100
            node_usage_percents[n['name']] = percent
            
            # 控制台即时日志，方便排查“为什么选这个点”
            print(f"[Decision] Load Check | Node: {n['name']} | Usage: {usage:.3f} | Capacity: {capacity:.1f} | Load: {percent:.2f}%")

        node_network_load_percents = self._calculate_network_load_percents(source_node, candidate_nodes, current_topo)

        self._record_metric_snapshot(
            source_node, candidate_nodes, current_topo,
            node_usage_percents, node_network_load_percents,
        )
        history = build_history_for_predict()
        prediction = fetch_prediction(history) if history else None
        alpha = _prediction_alpha()
        use_prediction = prediction is not None

        avg_compute = sum(n['compute'] for n in candidate_nodes) / len(candidate_nodes) if candidate_nodes else 1
        avg_power = sum(n['power'] for n in candidate_nodes) / len(candidate_nodes) if candidate_nodes else 1

        strategy = ""
        opt_param = 0.0
        selected_node = None
        cpu_weight = 0.7
        net_weight = 0.3

        # ---------------- 核心决策逻辑（当前值 + 预测值融合）----------------
        if b >= a and b >= c and b >= d and b > 0:
            strategy = "算力优先"
            pred_proc = prediction["procData"] if prediction else 0.0
            fused_scores = {}
            for n in candidate_nodes:
                name = n["name"]
                current_score = n["compute"]
                if use_prediction:
                    cpu_load = node_usage_percents.get(name, 0.0)
                    predicted_score = current_score - (pred_proc * cpu_load / 100.0)
                    fused_scores[name] = _fuse_score(current_score, predicted_score, alpha)
                else:
                    fused_scores[name] = current_score
                print(
                    f"[Decision] Compute | Node: {name} | Current: {current_score:.3f} | "
                    f"Fused: {fused_scores[name]:.3f} | pred={'on' if use_prediction else 'off'}"
                )
            selected_node = max(candidate_nodes, key=lambda n: fused_scores[n["name"]])
            opt_param = selected_node["compute"] / avg_compute if avg_compute else 0

        elif c >= a and c >= b and c >= d and c > 0:
            strategy = "能效优先"
            pred_proc = prediction["procData"] if prediction else 0.0
            fused_scores = {}
            for n in candidate_nodes:
                name = n["name"]
                power = n["power"] if n["power"] > 0 else float("inf")
                current_score = power
                if use_prediction:
                    cpu_load = node_usage_percents.get(name, 0.0)
                    predicted_score = power * (1.0 + pred_proc * cpu_load / 10000.0)
                    fused_scores[name] = _fuse_score(current_score, predicted_score, alpha)
                else:
                    fused_scores[name] = current_score
                print(
                    f"[Decision] Power | Node: {name} | Current: {current_score:.3f} | "
                    f"Fused: {fused_scores[name]:.3f} | pred={'on' if use_prediction else 'off'}"
                )
            selected_node = min(candidate_nodes, key=lambda n: fused_scores[n["name"]])
            opt_param = selected_node["power"] / avg_power if avg_power else 1

        elif d >= a and d >= b and d >= c and d > 0:
            strategy = "负载优先"
            pred_proc = prediction["procData"] if prediction else 0.0
            pred_trans = prediction["transData"] if prediction else 0.0
            avg_cpu = (
                sum(node_usage_percents.values()) / len(node_usage_percents)
                if node_usage_percents else 1.0
            )
            avg_net = (
                sum(node_network_load_percents.values()) / len(node_network_load_percents)
                if node_network_load_percents else 1.0
            )
            node_combined_load_percents = {}
            for n in candidate_nodes:
                name = n["name"]
                cpu_load = node_usage_percents.get(name, 100.0)
                net_load = node_network_load_percents.get(name, 100.0)
                current_score = cpu_weight * cpu_load + net_weight * net_load
                if use_prediction:
                    cpu_ratio = cpu_load / avg_cpu if avg_cpu > 0 else 1.0
                    net_ratio = net_load / avg_net if avg_net > 0 else 1.0
                    predicted_score = cpu_weight * pred_proc * cpu_ratio + net_weight * pred_trans * net_ratio
                    node_combined_load_percents[name] = _fuse_score(current_score, predicted_score, alpha)
                else:
                    node_combined_load_percents[name] = current_score
                print(
                    f"[Decision] Combined Load | Node: {name} | CPU: {cpu_load:.2f}% | "
                    f"Network: {net_load:.2f}% | Current: {current_score:.2f} | "
                    f"Fused: {node_combined_load_percents[name]:.2f} | pred={'on' if use_prediction else 'off'}"
                )

            selected_node = min(
                candidate_nodes,
                key=lambda n: node_combined_load_percents.get(n["name"], 100.0),
            )
            avg_load_pct = (
                sum(node_combined_load_percents.values()) / len(candidate_nodes)
                if candidate_nodes else 1
            )
            selected_load = node_combined_load_percents[selected_node["name"]]
            opt_param = selected_load / avg_load_pct if avg_load_pct > 0 else 0

        else:
            strategy = "时延优先"
            pred_delay = prediction["maxDelay"] if prediction else 0.0
            node_delays = {}
            for n in candidate_nodes:
                name = n["name"]
                _, dist = dijkstra_path(current_topo, source_node, name)
                q_count = self._get_queue_delay(name)
                queue_latency = q_count * 100
                current_score = dist + queue_latency
                if use_prediction:
                    predicted_score = dist + pred_delay + queue_latency
                    node_delays[name] = _fuse_score(current_score, predicted_score, alpha)
                else:
                    node_delays[name] = current_score
                print(
                    f"[Decision] Node {name} | Net: {dist}ms | Queue: {q_count} "
                    f"(cost: {queue_latency}ms) | Current: {current_score}ms | "
                    f"Fused: {node_delays[name]:.2f}ms | pred={'on' if use_prediction else 'off'}"
                )

            selected_node = min(
                candidate_nodes,
                key=lambda n: node_delays.get(n["name"], float("inf")),
            )
            avg_delay = sum(node_delays.values()) / len(candidate_nodes) if candidate_nodes else 1
            selected_delay = node_delays.get(selected_node["name"], 0)
            opt_param = selected_delay / avg_delay if avg_delay > 0 else 0

        # 处理节点 c
        target_node = selected_node['name']
        print(f"[Decision] Selected processing node: {target_node} (strategy: {strategy})")
        
        # ============ 构造完整传输路径：source -> c -> destination ============
        path_a_to_c, dist_a_to_c = dijkstra_path(current_topo, source_node, target_node)
        full_path = list(path_a_to_c)
        
        if destination and destination != target_node:
            path_c_to_b, dist_c_to_b = dijkstra_path(current_topo, target_node, destination)
            if path_c_to_b and len(path_c_to_b) > 1:
                full_path = full_path + path_c_to_b[1:]

        # 根据甲方最新要求，精细化描述提升/降低指标
        if strategy == "算力优先":
            # 算力是越高越好，计算提升了多少
            pct = (opt_param - 1.0) * 100 if opt_param > 1 else 0.0
            formatted_param = f"算力相对集群平均提升了{pct:.1f}%"
        else:
            # 负载、能耗、时延都是越低越好，计算降低了多少
            # 例如：当前 0.8 / 平均 1.0 = 降低了 20%
            pct = (1.0 - opt_param) * 100 if opt_param < 1.0 else 0.0
            # 取策略名称的前两个字，如“负载”、“能效”、“时延”
            label = strategy[:2] 
            formatted_param = f"{label}相对算力优先降低了{pct:.1f}%"

        decision_log = {
            'timestamp': time.time(),
            'source_node': source_node,
            'nodeName': target_node,
            'nodeIp': selected_node['ip'],
            'transmission_path': " -> ".join(full_path),
            'strategy': strategy,
            'relative_optimization_param': formatted_param,
            'destination_node': destination,
            'prediction_used': use_prediction,
            'prediction_alpha': alpha if use_prediction else None,
        }

        # 异步/非阻塞地发送给 Java 后端写入数据库 (端口 8081)
        try:
            db_payload = {
                "timestamp": decision_log["timestamp"],
                "sourceNode": decision_log["source_node"],
                "nodeName": decision_log["nodeName"],
                "nodeIp": decision_log["nodeIp"],
                "transmissionPath": decision_log["transmission_path"],
                "strategy": decision_log["strategy"],
                "relativeOptimizationParam": opt_param, # 这里必须传原始浮点数，不能传带百分号的字符串
                "destinationNode": destination
            }
            # 开启线程或直接发，这里简单设置 timeout 防卡死
            import threading
            def send_log(payload):
                try:
                    # 从 settings 动态读取 Java 后端地址
                    target_host = getattr(settings, 'ZKSERVER_HOST', '10.112.130.111')
                    requests.post(f"http://{target_host}:8081/deploy/add", json=payload, timeout=3)
                except Exception as e:
                    print(f"数据库打点失败: {e}")
            threading.Thread(target=send_log, args=(db_payload,), daemon=True).start()
            
        except Exception as e:
            print(f"准备打点数据出错: {e}")

        return decision_log


# ==========================================
# 4. 异步队列引擎与隔离文件夹生成机制
# ==========================================
scheduler = Scheduler()
PROCESSING_TASKS = set()  # 防止轮询重复触发
executor = ThreadPoolExecutor(max_workers=10)
_WORKER_LOCK = threading.Lock()
_WORKER_STARTED = False

def add_to_queue(image_file, a, b, c, d, destination=None, source=None):
    """请求入口：任务直接走原生调度，再推到各子节点的 queue 抽屉里"""
    task_id = str(uuid.uuid4())
    ext = os.path.splitext(image_file.name)[1]
    
    # 调度决策（支持源节点与目的节点约束）
    decision = scheduler.make_decision(a, b, c, d, destination, source)
    node_name = decision.get('nodeName', 'unknown')
    
    # 动态构建天选节点的专属队列文件夹
    node_queue_dir = os.path.join(QUEUE_BASE_DIR, node_name)
    if not os.path.exists(node_queue_dir):
        os.makedirs(node_queue_dir)
        
    try:
        image_file.seek(0)  # 强制重置指针防止读到空
    except:
        pass

    save_path = os.path.join(node_queue_dir, f"{task_id}{ext}")
    
    with open(save_path, 'wb+') as dest_file:
        for chunk in image_file.chunks():
            dest_file.write(chunk)

    # [加固] 校验文件是否写入成功且内容不为空
    if not os.path.exists(save_path) or os.path.getsize(save_path) == 0:
        print(f"[Error] Failed to save image {save_path}, file is empty!")
        # 抛出异常由 views 捕获
        raise IOError("保存图片文件失败或文件为空")

    task_json = {
        'task_id': task_id,
        'image_path': save_path,
        'decision': decision,
        'timestamp': time.time()
    }
    
    # Task JSON 进入独立文件夹排队（这也增加了该节点的时延计分）
    with open(os.path.join(node_queue_dir, f"{task_id}.json"), 'w') as jf:
        json.dump(task_json, jf)
        
    print(f"[Queue] Task {task_id} scheduled to {node_name} under strategy {decision.get('strategy')}")
    return task_id


def process_single_task(task_path, task_data):
    """真正将数据打往边缘节点去执行检测的网络线程"""
    task_id = task_data['task_id']
    decision = task_data.get('decision', {})
    node_ip = decision.get('nodeIp', '')
    node_name = decision.get('nodeName', '')
    image_path = task_data['image_path']
    
    print(f"[{task_id}] Processing on {node_name} ({node_ip})...")
    
    try:
        # 1. 业务推理请求
        ai_predict_url = f"http://{node_ip}:30094/api/stream/predict"
        
        with open(image_path, 'rb') as img_f:
            blob = img_f.read()

        if not blob:
            raise ValueError(f"Image data at {image_path} is unexpectedly empty!")

        print(f"[{task_id}] Sending to edge ({len(blob)} bytes)...")
        predict_resp = requests.post(
            ai_predict_url,
            data=blob,
            headers={'Content-Type': 'application/octet-stream'},
            timeout=120
        )
        predict_resp.raise_for_status()
        
        # 记录原始返回的前 200 个字符，便于诊断
        raw_text = predict_resp.text
        print(f"[{task_id}] Raw Response from {node_name} (first 200 chars): {raw_text[:200]}")
        
        try:
            predict_data = predict_resp.json()
        except:
            print(f"[{task_id}] Warning: Response is not valid JSON. Using raw text as result.")
            predict_data = {"value": raw_text}

        # 3. 结果识别与坏数据过滤
        img_result = predict_data.get('value') or predict_data.get('image') or predict_data.get('result') or ""

        # [加固] 识别 OpenCV 报错字符串
        if "error" in raw_text.lower() or "Assertion failed" in raw_text:
            print(f"[{task_id}] Detected model service error: {raw_text[:100]}...")
            result = {
                'status': 'error',
                'detail': f'算法端报错: {raw_text[:200]}',
                'finish_time': time.time()
            }
        else:
            result = {
                'status': 'done',
                'nodeName': node_name,
                'nodeIp': node_ip,
                'result': img_result,
                'finish_time': time.time(),
                'decision_log': decision
            }
            
            # ============ ?4???????????????? b ============
            dest_node_name = decision.get('destination_node')
            if dest_node_name:
                if dest_node_name == node_name:
                    print(f"[{task_id}] Destination equals processing node ({node_name}), still forwarding for local persistence")
                try:
                    # Resolve destination node IP
                    dest_ip = _resolve_node_ip(dest_node_name)
                    if dest_ip:
                        forward_payload = {
                            'task_id': task_id,
                            'source_node': decision.get('source_node', ''),
                            'processing_node': node_name,
                            'destination_node': dest_node_name,
                            'result': img_result,
                            'timestamp': time.time()
                        }
                        # Try multiple receiver endpoints. The model service on :30094 may not expose save API.
                        custom_tpl = str(getattr(settings, 'RESULT_FORWARD_URL_TEMPLATE', '') or '').strip()
                        forward_urls = []
                        if custom_tpl:
                            try:
                                forward_urls.append(custom_tpl.format(ip=dest_ip, node=dest_node_name))
                            except Exception as tpl_err:
                                print(f"[{task_id}] Invalid RESULT_FORWARD_URL_TEMPLATE: {tpl_err}")
                        forward_urls.extend([
                            f"http://{dest_ip}:30094/api/data",
                            f"http://{dest_ip}:30094/api/data/",
                            f"http://{dest_ip}:30094/api/result/save",
                            f"http://{dest_ip}:8000/inference/api/result/save",
                            f"http://{dest_ip}:8000/inference/api/result/save/",
                            f"http://{dest_ip}:8000/inference/result/save",
                            f"http://{dest_ip}:8000/inference/result/save/",
                            f"http://{dest_ip}:30080/inference/api/result/save",
                            f"http://{dest_ip}:30080/inference/api/result/save/",
                            f"http://{dest_ip}:30080/inference/result/save",
                            f"http://{dest_ip}:30080/inference/result/save/",
                        ])
                        # Keep order while de-duplicating
                        forward_urls = list(dict.fromkeys(forward_urls))

                        forward_errors = []
                        for forward_url in forward_urls:
                            try:
                                payload = forward_payload
                                if "/api/data" in forward_url:
                                    payload = {
                                        "action": "save_result",
                                        "args": forward_payload
                                    }

                                fwd_resp = requests.post(forward_url, json=payload, timeout=30)
                                if 200 <= fwd_resp.status_code < 300:
                                    if "/api/data" in forward_url:
                                        try:
                                            data = fwd_resp.json()
                                        except Exception:
                                            data = {}
                                        if isinstance(data, dict) and data.get("status") == "err":
                                            forward_errors.append(
                                                f"{forward_url} -> HTTP {fwd_resp.status_code}, Body={str(data)[:200]}"
                                            )
                                            continue
                                    print(
                                        f"[{task_id}] Result forwarded to {dest_node_name} ({dest_ip}) "
                                        f"via {forward_url}: HTTP {fwd_resp.status_code}"
                                    )
                                    break

                                allow = fwd_resp.headers.get('Allow', '')
                                body = (fwd_resp.text or '')[:200]
                                forward_errors.append(
                                    f"{forward_url} -> HTTP {fwd_resp.status_code}, Allow={allow}, Body={body}"
                                )
                            except Exception as e:
                                forward_errors.append(f"{forward_url} -> {e}")
                        else:
                            raise RuntimeError(" | ".join(forward_errors))
                    else:
                        print(f"[{task_id}] Cannot resolve IP for destination node '{dest_node_name}', skipping forwarding")
                except Exception as fwd_err:
                    # Forwarding failure should not fail the main inference flow
                    print(f"[{task_id}] Result forwarding to {dest_node_name} failed: {fwd_err}")
    except Exception as e:
        print(f"[{task_id}] Process Error: {e}")
        result = {
            'status': 'error',
            'detail': str(e),
            'finish_time': time.time()
        }
        
    # 推理彻底结束，销毁一切占位数据，让该节点释放排队名额！
    result_path = os.path.join(RESULT_DIR, f'{task_id}.json')
    with open(result_path, 'w') as rf:
        json.dump(result, rf)
        
    if os.path.exists(task_path):
        os.remove(task_path)
    if os.path.exists(image_path):
        try:
            os.remove(image_path)
        except:
            pass
            
    PROCESSING_TASKS.remove(task_id)


def queue_worker():
    """超高速分发轮询引擎"""
    print("[INFO] Python Native Scheduler Worker started.")
    while True:
        try:
            # 扫描所有各显神通的节点队列抽屉
            if not os.path.exists(QUEUE_BASE_DIR):
                time.sleep(1)
                continue
                
            for node_name in os.listdir(QUEUE_BASE_DIR):
                node_dir = os.path.join(QUEUE_BASE_DIR, node_name)
                if not os.path.isdir(node_dir):
                    continue
                    
                # 遍历当前节点下的老实排队文件
                json_files = sorted([f for f in os.listdir(node_dir) if f.endswith('.json')])
                for f in json_files:
                    task_id = f.replace('.json', '')
                    if task_id in PROCESSING_TASKS:
                        continue 
                        
                    task_path = os.path.join(node_dir, f)
                    try:
                        with open(task_path, 'r') as jf:
                            task_data = json.load(jf)
                            
                        # 加入防并发重池，开启多线程投递
                        PROCESSING_TASKS.add(task_id)
                        executor.submit(process_single_task, task_path, task_data)
                    except Exception as e:
                        print(f"Error reading task {task_path}: {e}")
                        
        except Exception as e:
            print(f"[CRITICAL] Worker Loop Error: {e}")
            
        time.sleep(0.2)  # 提速：从 1s 缩短到 0.1s

def start_worker():
    global _WORKER_STARTED
    with _WORKER_LOCK:
        if _WORKER_STARTED:
            return
        _WORKER_STARTED = True
        t = threading.Thread(target=queue_worker, daemon=True, name="inference-queue-worker")
        t.start()
