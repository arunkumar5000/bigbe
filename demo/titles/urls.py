from django.contrib import admin
from django.urls import path, include
from . import views

urlpatterns=[
    path("get_titles/", views.GetTitles.as_view())
]