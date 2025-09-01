import uuid
from django.db import models
from app.models import *
from contentApp import schemas
from typing import List
# Create your models here.


CONTENT_TYPES = (
    ("video","video"),
    ("game", "game"),
    ("worksheet","worksheet"),
    ("document","document"),
    ("quiz","quiz"),
    ("youtube","youtube"),
)

CONTENT_CATEGORIES = [
    "Lesson Plan",
    "Lessons",
    "Assessments/Worksheets",
    "Project Ideas",
    "Past Questions",
]


class Thumbnail(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    image = models.ImageField(upload_to='content/thumbnails/')



class Content(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    content_type = models.CharField(choices=CONTENT_TYPES, max_length=200)
    title = models.CharField(max_length=250)
    description = models.TextField(blank=True, null=True)
    subject = models.ManyToManyField(Subject, related_name="contents", blank=True)
    languages = models.JSONField(default=list)
    grade_levels = GradeLevelsField()
    content_file = models.FileField(upload_to="content/files/", null=True, blank=True)
    content_snippet_file = models.FileField(upload_to='content/snippet_files/', null=True, blank=True)
    categories = CategoriesField(default=list)
    keywords = models.JSONField(default=list)
    curriculum = models.ManyToManyField(Curriculum, related_name='contents', blank=True)
    thumbnails = models.ManyToManyField(Thumbnail, related_name="contents", blank=True)
    owner = models.ForeignKey(Publisher, blank=True, null=True, related_name='contents', on_delete=models.CASCADE)
    date_created = models.DateField(blank=True, null=True, auto_now_add=True)
    view_count = models.IntegerField(blank=True, default=0)
    catalogue = models.CharField(max_length=100, choices=BOOK_CATALOGUES, blank=True, default='SLATE')
    quiz_config = models.JSONField(default=dict)
    content_views_count = models.IntegerField(default=0)
    status = models.CharField(choices=PUBLICATION_STATUS, default="DRAFT", blank=True, max_length=33)
    buy_available = models.BooleanField(default=False)
    buy_price = models.IntegerField(blank=True, null=True)
    content_url = models.URLField(blank=True, null=True)
    related_contents = models.ManyToManyField('self', blank=True)
    skills: List[schemas.StandardCommonSchema] = models.JSONField(default=list, blank=True)
    
    
    def __str__(self):
        return self.title
    

class School(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    name = models.CharField(max_length=250)
    school_code = models.CharField(max_length=24)
    slate_id = models.UUIDField()
    subscription_detail = models.JSONField(default=dict)
    brought_contents = models.JSONField(default=list)