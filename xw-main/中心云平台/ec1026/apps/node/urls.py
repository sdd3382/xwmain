# -*- coding: utf-8 -*-
# @Time: 2/19 17:12
# @DESC:
from django.urls import path
from .views import *

urlpatterns = [
    path("node/", NodeView.as_view()),
    path("join/", NodeJoinView.as_view()),
    path("label/", NodeLabelView.as_view()),
    path("node/<str:name>/", NodeView.as_view()),
    path("search/", NodeSearch.as_view()),
    path("image/", NodeImageView.as_view()),
    path("stk/", STK.as_view()),
]
