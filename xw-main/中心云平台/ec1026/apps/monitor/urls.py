# -*- coding: utf-8 -*-
# @Time: 2/19 17:12
# @DESC:
from django.urls import path

from .views import *

urlpatterns = [
    path("monitor/NodeNum/", NodeNum.as_view()),
    path("monitor/NodeMessage/", NodeMessage.as_view()),
    path("monitor/ReceiveRate/", ReceiveRate.as_view()),
    path("monitor/TransmitRate/", TransmitRate.as_view()),
    path("monitor/CpuUsage/", CpuUsage.as_view()),
    path("monitor/MemoryUsage/", MemoryUsage.as_view()),
    path("monitor/RangeCpuUsage/", RangeCpuUsage.as_view()),
    path("monitor/RangeMemoryUsage/", RangeMemoryUsage.as_view()),
    path("monitor/RangeReceiveRate/", RangeReceiveRate.as_view()),
    path("monitor/RangeTransmitRate/", RangeTransmitRate.as_view()),
    path("monitor/ContainerNum/", ContainerNum.as_view()),
    path("monitor/AppNum/", AppNum.as_view()),
    path("monitor/AllCpuUsage/", AllCpuUsage.as_view()),
    path("monitor/AllMemUsage/", AllMemUsage.as_view()),
    path("monitor/AllTransmit/", AllTransmit.as_view()),
    path("monitor/SVCMemsage/", SVCMemsage.as_view()),
    path("monitor/SVCCPUUsage/", SVCCPUUsage.as_view()),
    path("monitor/alerts/", Alerts.as_view()),

]
