from django.urls import path
from .views import (
    InferenceDispatchView,
    InferenceWeightView,
    InferenceQueueView,
    InferenceResultView,
    ResultSaveView,
    TopologyView,
)

urlpatterns = [
    # 同步调度
    path('dispatch/', InferenceDispatchView.as_view()),
    # 异步调度（队列模式）
    path('queue/submit/', InferenceQueueView.as_view()),
    # 结果查询
    path('queue/result/<str:task_id>/', InferenceResultView.as_view()),
    # 协同调度结果落盘（供其它节点转发调用）
    path('result/save/', ResultSaveView.as_view()),
    path('result/save', ResultSaveView.as_view()),
    path('api/result/save/', ResultSaveView.as_view()),
    path('api/result/save', ResultSaveView.as_view()),
    # 权重计算代理
    path('weight/', InferenceWeightView.as_view()),
    # 拓扑数据
    path('topology/', TopologyView.as_view()),
]
