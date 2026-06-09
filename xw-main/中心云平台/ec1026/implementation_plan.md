# XW 平台：从假调度到真调度的改造方案

## 背景

当前 xw 项目的计算卸载流程存在严重问题：

1. **前端直连边缘节点**：Vue 前端直接调 Java 后端获取调度结果后，**浏览器直接向边缘节点发送图片**（`fetch(predictUrl, ...)`），Python 后端完全被绕过
2. **前端硬编码 IP**：Java 后端地址 `10.112.130.111:8081` 写死在前端代码中
3. **调度策略不够真实**：虽然 Java [OffLoadService](file:///d:/Develop/XW%E5%B9%B3%E5%8F%B0%E6%9D%90%E6%96%99/%E4%BB%A3%E7%A0%81/xw/%E4%B8%AD%E5%BF%83%E4%BA%91%E5%B9%B3%E5%8F%B0/zkserver/src/main/java/com/fnl/zkserver/service/impl/OffLoadService.java#17-87) 已具备从 k8s 获取真实节点和 AOS 调度的能力，但节点指标（CPU 负载、传输速率等）仍是随机生成的
4. **无任务队列**：图片来了立刻发送，无法处理并发、无等待时延预估

**目标架构**（参考 syn-cloudedge）：

```
前端 → Python后端(ec1026) → Java后端(zkserver)调度决策
                ↓
       Python后端 → 边缘节点计算 → 返回结果 → 前端
```

核心变化：**前端只跟 Python 后端交互**，Python 后端负责调度编排（调 Java）和任务转发（发图到边缘节点）。

## User Review Required

> [!IMPORTANT]
> **异步队列设计选择**：你提到 syn-cloudedge 通过"文件夹存储图片 + 时间戳排序"来实现异步等待。下面的方案在 Python 端实现了这个文件队列模式。但如果你期望更简单的同步方案（前端等着后端返回结果），我也可以先做同步版本再加队列，请确认偏好。

> [!IMPORTANT]
> **边缘节点推理接口**：当前边缘节点的接口是 `POST /api/stream/predict`，请求体为图片二进制流，返回 `{"value": "base64图片"}`。改造后 Python 后端会使用相同的接口。请确认这个接口在所有边缘节点上都一致。

---

## Proposed Changes

### Phase 1: Python 后端新增推理调度 API

在 `ec1026` 中新建一个 `inference` Django app，提供一个统一入口 `/inference/dispatch/`，完成：接收图片 → 调 Java 获取调度决策 → 转发图片到目标边缘节点 → 返回推理结果。

---

#### [NEW] [apps.py](file:///d:/Develop/XW平台材料/代码/xw/中心云平台/ec1026/apps/inference/__init__.py)

新建 `inference` Django app 模块。

#### [NEW] [views.py](file:///d:/Develop/XW平台材料/代码/xw/中心云平台/ec1026/apps/inference/views.py)

核心调度视图，包含：

- **`InferenceDispatchView`** (POST `/inference/dispatch/`)
  1. 从请求中接收图片文件 + 策略权重 (a, b, c, d)
  2. 调用 Java 后端 `/offload/` 获取调度决策（目标节点 IP、名称、aiPredictUrl）
  3. 将图片二进制转发到 `aiPredictUrl`（边缘节点的 `/api/stream/predict`）
  4. 返回结果给前端：`{ nodeName, nodeIp, result (base64图片), queueInfo }`

- **`InferenceWeightView`** (POST `/inference/weight/`)
  - 代理 Java 后端 `/weight/` 接口，前端不再直连 Java

#### [NEW] [urls.py](file:///d:/Develop/XW平台材料/代码/xw/中心云平台/ec1026/apps/inference/urls.py)

```python
urlpatterns = [
    path('dispatch/', InferenceDispatchView.as_view()),
    path('weight/', InferenceWeightView.as_view()),
]
```

#### [MODIFY] [urls.py](file:///d:/Develop/XW平台材料/代码/xw/中心云平台/ec1026/EcDashboard/urls.py)

在主 url 配置中注册 `inference` app 路由：
```python
path('inference/', include('apps.inference.urls')),
```

---

### Phase 2: 文件队列模块（异步等待 + 时延预估）

参考 syn-cloudedge 的"文件夹 + 时间戳"方式，在 Python 后端实现任务排队。

---

#### [NEW] [task_queue.py](file:///d:/Develop/XW平台材料/代码/xw/中心云平台/ec1026/apps/inference/task_queue.py)

文件队列管理器：

- **入队**：将图片保存到 `QUEUE_DIR/` 下，文件名为 `{timestamp}_{uuid}.bin`
- **出队**：扫描目录，按时间戳排序，取最小时间戳的文件进行处理
- **时延预估**：`estimated_wait = queue_size * avg_transfer_time`（`avg_transfer_time` 为可配置常量，默认 2 秒/张）
- **队列状态**：返回当前队列长度和预估等待时间

后台线程 `QueueWorker` 持续轮询队列目录，按 FIFO 顺序处理任务，每个任务：
1. 读取图片文件
2. 调 Java `/offload/` 获取目标节点
3. 转发到边缘节点
4. 将结果写入结果目录 `RESULT_DIR/{task_id}.json`
5. 删除队列中的原始文件

#### [MODIFY] [views.py](file:///d:/Develop/XW平台材料/代码/xw/中心云平台/ec1026/apps/inference/views.py)

新增端点：

- **`InferenceQueueView`** (POST `/inference/queue/submit/`)
  - 异步模式：图片入队，立即返回 `{ taskId, estimatedWait, queuePosition }`
  
- **`InferenceResultView`** (GET `/inference/queue/result/<task_id>/`)
  - 轮询结果：返回 `{ status: "waiting"|"processing"|"done", result? }`

---

### Phase 3: 前端改造

将前端从"直连 Java + 直连边缘节点"改为"只调 Python 后端"。

---

#### [MODIFY] [index.vue](file:///d:/Develop/XW平台材料/代码/xw/中心云平台/satelite-cloud-platform-master/src/views/computeOffLoad/computeManage/index.vue)

改动要点：

1. **删除所有硬编码 IP**（`http://10.112.130.111:8081/...`、`http://10.112.245.207:30094/...`）
2. **[attest()](file:///d:/Develop/XW%E5%B9%B3%E5%8F%B0%E6%9D%90%E6%96%99/%E4%BB%A3%E7%A0%81/xw/%E4%B8%AD%E5%BF%83%E4%BA%91%E5%B9%B3%E5%8F%B0/satelite-cloud-platform-master/src/views/computeOffLoad/computeManage/index.vue#357-417) 方法**：改为调 Python 后端 `/inference/weight/` 代替直调 Java `/weight/`
3. **[confirm()](file:///d:/Develop/XW%E5%B9%B3%E5%8F%B0%E6%9D%90%E6%96%99/%E4%BB%A3%E7%A0%81/xw/%E4%B8%AD%E5%BF%83%E4%BA%91%E5%B9%B3%E5%8F%B0/satelite-cloud-platform-master/src/views/computeOffLoad/computeManage/index.vue#619-654) 方法**：
   - 改为上传图片到 Python 后端 `/inference/dispatch/`（同步模式）或 `/inference/queue/submit/`（异步模式）
   - Python 后端返回调度节点名 + 推理结果
   - 不再从前端 `fetch` 边缘节点
4. **使用环境变量 / Vue 配置**：API 基础 URL 通过 [.env.development](file:///d:/Develop/XW%E5%B9%B3%E5%8F%B0%E6%9D%90%E6%96%99/%E4%BB%A3%E7%A0%81/xw/%E4%B8%AD%E5%BF%83%E4%BA%91%E5%B9%B3%E5%8F%B0/satelite-cloud-platform-master/.env.development) / [.env.production](file:///d:/Develop/XW%E5%B9%B3%E5%8F%B0%E6%9D%90%E6%96%99/%E4%BB%A3%E7%A0%81/xw/%E4%B8%AD%E5%BF%83%E4%BA%91%E5%B9%B3%E5%8F%B0/satelite-cloud-platform-master/.env.production) 配置

#### [MODIFY] [computeManage.js](file:///d:/Develop/XW平台材料/代码/xw/中心云平台/satelite-cloud-platform-master/src/api/computeManage.js)

新增 API 调用函数：
```js
export function dispatchInference(formData) { ... }
export function getInferenceWeight(data) { ... }
export function submitToQueue(formData) { ... }
export function pollResult(taskId) { ... }
```

---

### Phase 4: Java 后端增强节点真实指标

让调度算法用上更真实的节点指标，而非随机生成。

---

#### [MODIFY] [OffLoadService.java](file:///d:/Develop/XW平台材料/代码/xw/中心云平台/zkserver/src/main/java/com/fnl/zkserver/service/impl/OffLoadService.java)

- 调 Django 的 `/node/node/` 接口时，同时获取 `cpuPercent`、`memoryPercent` 等真实指标
- 将这些真实指标注入 `generate.set()` 和 [load](file:///d:/Develop/XW%E5%B9%B3%E5%8F%B0%E6%9D%90%E6%96%99/%E4%BB%A3%E7%A0%81/xw/%E4%B8%AD%E5%BF%83%E4%BA%91%E5%B9%B3%E5%8F%B0/satelite-cloud-platform-master/src/views/computeOffLoad/computeManage/index.vue#367-394) 的参数中，替代当前的随机值

#### [MODIFY] [GetClass.java](file:///d:/Develop/XW平台材料/代码/xw/中心云平台/zkserver/src/main/java/com/fnl/zkserver/Util/GetClass.java)

- [getEdgeNodes()](file:///d:/Develop/XW%E5%B9%B3%E5%8F%B0%E6%9D%90%E6%96%99/%E4%BB%A3%E7%A0%81/xw/%E4%B8%AD%E5%BF%83%E4%BA%91%E5%B9%B3%E5%8F%B0/zkserver/src/main/java/com/fnl/zkserver/Util/GetClass.java#120-164) 方法扩展返回值，除了 `ip → name` 映射外，还返回 `cpuPercent`、`memoryPercent`、`cpuCapacity` 等字段

#### [MODIFY] [generate.java](file:///d:/Develop/XW平台材料/代码/xw/中心云平台/zkserver/src/main/java/com/fnl/zkserver/load/generate.java)

- [set()](file:///d:/Develop/XW%E5%B9%B3%E5%8F%B0%E6%9D%90%E6%96%99/%E4%BB%A3%E7%A0%81/xw/%E4%B8%AD%E5%BF%83%E4%BA%91%E5%B9%B3%E5%8F%B0/satelite-cloud-platform-master/src/views/computeOffLoad/computeManage/index.vue#661-664) 方法接受真实节点指标参数，而非随机生成

---

## 架构对比

### 当前流程（假调度）

```mermaid
sequenceDiagram
    participant FE as 前端 Vue
    participant Java as Java 后端
    participant Edge as 边缘节点

    FE->>Java: POST /weight/ (策略选择)
    Java-->>FE: 权重 {a,b,c,d}
    FE->>Java: POST /offload/ (请求调度)
    Java-->>FE: {nodeName, aiPredictUrl}
    FE->>Edge: POST /api/stream/predict (直接发图片!)
    Edge-->>FE: {value: base64结果}
```

### 改造后流程（真调度）

```mermaid
sequenceDiagram
    participant FE as 前端 Vue
    participant Py as Python 后端
    participant Java as Java 后端
    participant Edge as 边缘节点

    FE->>Py: POST /inference/dispatch/ (上传图片+权重)
    Py->>Java: POST /offload/ (请求调度决策)
    Java-->>Py: {nodeName, nodeIp, aiPredictUrl}
    Py->>Edge: POST /api/stream/predict (转发图片)
    Edge-->>Py: {value: base64结果}
    Py-->>FE: {nodeName, result, queueInfo}
```

---

## 实施顺序

| 阶段 | 优先级 | 说明 |
|------|-------|------|
| Phase 1 | **最高** | Python API 是核心枢纽，必须先完成 |
| Phase 3 | **高** | 前端改造紧跟 Phase 1，可联调验证 |
| Phase 2 | 中 | 文件队列是增强功能，可后续加入 |
| Phase 4 | 中 | 节点真实指标增强调度精度，可并行做 |

建议先做 **Phase 1 + Phase 3** 形成可工作的端到端真调度链路，再迭代加入 Phase 2 和 Phase 4。

---

## Verification Plan

### 自动化测试
- Python 后端 `inference` app 的 API 单元测试（mock Java 和边缘节点接口）
- 前端修改后检查 `npm run build` 无报错

### 手动验证
1. 启动 ec1026 + zkserver，上传一张图片走完整流程
2. 确认前端不再直连 Java/边缘节点（浏览器 Network 面板只有发给 Python 后端的请求）
3. 确认调度结果（nodeName）和推理结果（base64图片）都能正确展示
