from django.shortcuts import render
from django.db import models
from rest_framework.views import APIView
from django.http import JsonResponse
from .models import *
# Create your views here.



class GetTitles(APIView):

    def post(self, request):
        return JsonResponse({"H": "H"})

    def get(self, request):
        ti = Title.objects.filter(id = 1)
        print(ti)
        print("GET METHOD CALLED")
        return JsonResponse({"message": "API working"})