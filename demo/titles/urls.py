from django.contrib import admin
from django.urls import path, include
from . import views

urlpatterns=[
    path("get_titles/", views.GetTitles.as_view()),
    path("set_posts/", views.SetTitles.as_view()),
    path("shorts/", views.GetShorts.as_view()),
    path("reset_posts/", views.ResetTitles.as_view())
]