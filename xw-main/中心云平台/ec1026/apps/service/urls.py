# -*- coding: utf-8 -*-
# @Time: 2/19 17:12
# @DESC:
from django.urls import path
from .views import *

urlpatterns = [
    path("service/", ServiceView.as_view()),
    path("service/<str:namespace>/", ServiceView.as_view()),
    path("service/<str:namespace>/<str:name>/", ServiceView.as_view()),
]
