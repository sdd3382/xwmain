# -*- coding: utf-8 -*-
# @Time: 2/19 17:12
# @DESC:
from django.urls import path
from .views import *

urlpatterns = [
    path("list/", Deployment.as_view()),
    path("open/", ThreadOpen.as_view()),
    path("close/", ThreadClose.as_view()),
]
