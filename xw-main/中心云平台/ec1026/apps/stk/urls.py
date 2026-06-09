# -*- coding: utf-8 -*-
# @Time: 2/19 17:12
# @DESC:
from django.urls import path

from .views import *

urlpatterns = [
    path("division/", Cluster.as_view()),
    path("forward/<str:ip>/<int:port>/", Forward.as_view()),
]
