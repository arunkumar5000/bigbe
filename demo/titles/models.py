from django.db import models

# Create your models here.


from django.db import models


class Title(models.Model):
    title = models.CharField(max_length=255)

    class Meta:
        db_table = "titles_title"
        managed = False


class TitleDetail(models.Model):
    title = models.ForeignKey(
        Title,
        on_delete=models.CASCADE,
        related_name="details"
    )
    title_image = models.CharField(max_length=255)
    summary = models.CharField(max_length=1000)

    class Meta:
        db_table = "titles_titledetail"
        managed = False