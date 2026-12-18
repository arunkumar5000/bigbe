from django.shortcuts import render
from django.db import models
from rest_framework.views import APIView
from django.http import JsonResponse
from .models import *
from rest_framework.parsers import JSONParser
from rest_framework import status
from django.db import transaction
from django.db import connection
# Create your views here.



class GetTitles(APIView):
    parser_classes = [JSONParser]
    
    def get(self, request):
        try:
            titles_for_today = Title.objects.prefetch_related("details")
            title_response = []

            for title in titles_for_today:
                for detail in title.details.all():
                    title_response.append({"id": title.id, "title": title.title, "title_image": detail.title_image})

            return JsonResponse({"message": "API working", "data": title_response})
        except Exception as e:
            return JsonResponse({"status_code": status.HTTP_500_INTERNAL_SERVER_ERROR, "response": str(e)})


class SetTitles(APIView):
    parser_classes = [JSONParser]

    def post(self, request):
        try:

            today_posts = request.data.get('today_titles', [])

            with transaction.atomic():

                for title in today_posts:

                    title_instance = Title.objects.create(title = title.get('title'))

                    TitleDetail.objects.create(title = title_instance, title_image = title.get("title_image"), summary = title.get('summary'))

            return JsonResponse({"status_code":status.HTTP_200_OK, "message": "TITLES_UPLOAD_SUCCESS"})
        except Exception as e:
            print(str(e))
            return JsonResponse({"status_code":status.HTTP_500_INTERNAL_SERVER_ERROR, "message": "TITLES_UPLOAD_ERROR"})


class ResetTitles(APIView):

    def get(self, request):
        try:
            with transaction.atomic():
                TitleDetail.objects.all().delete()
                Title.objects.all().delete()

                with connection.cursor() as cursor:
                    cursor.execute("ALTER TABLE titles_titledetail AUTO_INCREMENT = 1")
                    cursor.execute("ALTER TABLE titles_title AUTO_INCREMENT = 1")
            return JsonResponse({"status_code": status.HTTP_200_OK, "response": "Success"})
        except Exception as e:
            return JsonResponse({"error": str(e)})