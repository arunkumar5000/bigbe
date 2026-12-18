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



# class GetTitles(APIView):
#     parser_classes = [JSONParser]
    
#     def get(self, request):
#         try:
#             titles_for_today = Title.objects.prefetch_related("details")
#             title_response = []

#             for title in titles_for_today:
#                 for detail in title.details.all():
#                     title_response.append({"id": title.id, "title": title.title, "title_image": detail.title_image})

#             return JsonResponse({"message": "API working", "data": title_response})
#         except Exception as e:
#             return JsonResponse({"status_code": status.HTTP_500_INTERNAL_SERVER_ERROR, "response": str(e)})


# class SetTitles(APIView):
#     parser_classes = [JSONParser]

#     def post(self, request):
#         try:

#             today_posts = request.data.get('today_titles', [])

#             with transaction.atomic():

#                 for title in today_posts:

#                     title_instance = Title.objects.create(title = title.get('title'))

#                     TitleDetail.objects.create(title = title_instance, title_image = title.get("title_image"), summary = title.get('summary'))

#             return JsonResponse({"status_code":status.HTTP_200_OK, "message": "TITLES_UPLOAD_SUCCESS"})
#         except Exception as e:
#             print(str(e))
#             return JsonResponse({"status_code":status.HTTP_500_INTERNAL_SERVER_ERROR, "message": "TITLES_UPLOAD_ERROR"})




from django.db import transaction
from rest_framework import status
from rest_framework.parsers import JSONParser
from rest_framework.response import Response
from rest_framework.views import APIView

# MAX_STORIES = 10

def _serialize(title, with_bullets=False):
    """One item per title, built from its first detail row."""
    details = list(title.details.all())          # uses the prefetch
    if not details:
        return None
    item = {
        "id": title.id,
        "title": title.title,
        "title_image": details[0].title_image,
        "summary": details[0].summary,
    }
    if with_bullets:
        item["bullets"] = [b.text for b in title.bullets.all()]
    return item


class GetTitles(APIView):

    def get(self, request):
        try:
            titles = (
                Title.objects.prefetch_related("details")
                .order_by("id")
            )
            data = [i for i in (_serialize(t) for t in titles) if i]
            print(data)
            return Response({"data": data})
        except Exception as e:
            print(str(e))
            return Response(
                {"message": "TITLES_FETCH_ERROR", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class GetShorts(APIView):
    """GET /api/shorts/  -> Shorts cards (same list, plus bullets)."""

    def get(self, request):
        try:
            titles = (
                Title.objects.prefetch_related("details", "bullets")
                .order_by("id")
            )
            data = [i for i in (_serialize(t, with_bullets=True) for t in titles) if i]
            return Response({"data": data})
        except Exception as e:
            return Response(
                {"message": "SHORTS_FETCH_ERROR", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class SetTitles(APIView):
    """POST /api/titles/set/  -> add stories with their bullets."""
    parser_classes = [JSONParser]

    def post(self, request):
        stories = request.data.get("today_titles")
        if not isinstance(stories, list) or not stories:
            return Response(
                {"message": "today_titles must be a non-empty list"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # validate everything first, so a bad item saves nothing
        for n, s in enumerate(stories, start=1):
            title = (s.get("title") or "").strip()
            summary = (s.get("summary") or "").strip()
            image = (s.get("title_image") or "").strip()
            bullets = s.get("bullets") or []
            if not title or not summary or not image:
                return Response(
                    {"message": f"Story {n}: title, title_image and summary are required"},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            if len(title) > 255 or len(image) > 255 or len(summary) > 1000:
                return Response(
                    {"message": f"Story {n}: title/image max 255 chars, summary max 1000"},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            if not isinstance(bullets, list) or any(
                not isinstance(b, str) or not b.strip() or len(b) > 300 for b in bullets
            ):
                return Response(
                    {"message": f"Story {n}: bullets must be a list of non-empty strings, max 300 chars each"},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        try:
            with transaction.atomic():
                for s in stories:
                    title = Title.objects.create(title=s["title"].strip())
                    TitleDetail.objects.create(
                        title=title,
                        title_image=s["title_image"].strip(),
                        summary=s["summary"].strip(),
                    )
                    TitleBullet.objects.bulk_create(
                        [TitleBullet(title=title, text=b.strip()) for b in s.get("bullets", [])]
                    )
            return Response(
                {"message": "TITLES_UPLOAD_SUCCESS", "count": len(stories)},
                status=status.HTTP_201_CREATED,
            )
        except Exception as e:
            return Response(
                {"message": "TITLES_UPLOAD_ERROR", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )




class ResetTitles(APIView):
    """DELETE /api/titles/reset/  -> remove everything and restart ids at 1."""

    def delete(self, request):
        try:
            with transaction.atomic():
                TitleBullet.objects.all().delete()
                TitleDetail.objects.all().delete()
                Title.objects.all().delete()

            # DDL commits on its own in MySQL, so it runs after the delete is committed
            with connection.cursor() as cursor:
                for table in ("titles_titlebullet", "titles_titledetail", "titles_title"):
                    cursor.execute(f"ALTER TABLE {table} AUTO_INCREMENT = 1")

            return Response({"message": "TITLES_RESET_SUCCESS"})
        except Exception as e:
            return Response(
                {"message": "TITLES_RESET_ERROR", "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )