# -*- coding: utf-8 -*-
# @Time: 2/19 17:12
# @DESC:
from django.urls import path
from .views import *

urlpatterns = [
    path("deployment/", DeploymentView.as_view()),
    path("search/", deploymentSearch.as_view()),
]
