from typing import Any
from django.db import models
from django.contrib.auth import get_user_model
import uuid
from datetime import timedelta
from django.db.models import Model
from django.utils import timezone
import base64
import os
from app.utils.constants import BOOK_CATALOGUES, education_levels as GRADE_LEVELS
from django.core.files.uploadedfile import InMemoryUploadedFile
from django.core.exceptions import ValidationError
from django.utils.text import slugify



SCHOOL_ROLES = (
    ("STAFF", "STAFF"),
    ("STUDENT", "STUDENT"),
    ("TEACHER", "TEACHER")
)

PUBLICATION_STATUS = (
    ("DRAFT", "DRAFT"),
    ("AWAITING_APPROVAL", "AWAITING_APPROVAL"),
    ("PUBLISHED", "PUBLISHED"),
    ("UNPUBLISHED", "UNPUBLISHED"),
    ("REJECTED", "REJECTED")
)


User = get_user_model()








CATEGORIES = [
    'Lesson Plan', 
    "Video Lessons",
    "Project Ideas",
    "Past Questions",
    "Worksheets",
    "Lesson Notes/Slides",
    "Assessments"
]





class GradeLevelsField(models.JSONField):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault('default', list)
        super().__init__(*args, **kwargs)

    def validate(self, value, model_instance):
        for level in value:
            if level not in GRADE_LEVELS:
                raise ValidationError(f"{level} is not a valid grade level.")
            
        return super().validate(value, model_instance)


class CategoriesField(models.JSONField):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        kwargs.setdefault('default', list)
        super().__init__(*args, **kwargs)

    def validate(self, value: Any, model_instance: Model) -> None:
        super().validate(value, model_instance)
        for category in value:
            if category not in CATEGORIES:
                raise ValidationError(f"{category} is not a valid category.")

class Client(models.Model):

    #REQUIRED
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    key = models.UUIDField(default=uuid.uuid4)
    name = models.TextField(null=False,blank=False)

    #NOT-REQUIRED
    description = models.TextField(null=True,blank=True)
    active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

class TimedAuthToken(models.Model):
    '''An auth token that expires.

    The token duration is specified on the model class as a timedelta
    named `token_validity_duration`.

    If you use the included TimedAuthTokenAuthentication then the
    expiration date is refreshed every time the token is used.

    Example:
        class MyUser(models.Model):
            token_validity_duration = timedelta(days=30)

        token = TimedAuthToken(user=MyUser())

    '''
    key = models.CharField(max_length=40, primary_key=True)
    created = models.DateTimeField(auto_now_add=True)
    last_used = models.DateTimeField(auto_now=True)
    expires = models.DateTimeField(blank=True)

    user = models.ForeignKey(User, on_delete=models.CASCADE)

    def __str__(self):
        return 'Token for %s, created %s, expires %s' % (
            self.user.get_username(), self.created, self.expires
        )

    def save(self, *args, **kwargs):
        if not self.key:
            self.key = self.generate_key()

        if not self.expires:
            self.calculate_new_expiration()

        super(TimedAuthToken, self).save(*args, **kwargs)

    def calculate_new_expiration(self):
        validity_duration = getattr(get_user_model(), 'token_validity_duration',
                                    timedelta(days=30))
        self.expires = timezone.now() + validity_duration

    @property
    def is_expired(self):
        return self.expires < timezone.now()

    @staticmethod
    def generate_key():
        return base64.urlsafe_b64encode(os.urandom(30)).decode()

class BookCategory(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    name = models.CharField(max_length=100)

class BookFormat(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    name = models.CharField(max_length=100)

class Curriculum(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    name = models.CharField(max_length=100)

class Subject(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    name = models.CharField(max_length=100)

class Book(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    primary_book_language = models.CharField(max_length=20, blank=True, null=True)
    name = models.CharField(max_length=200)
    subtitle = models.CharField(max_length=100, blank=True, null=True)
    contributors = models.JSONField(default=list, blank=True) 
    short_description = models.TextField(blank=True, null=True)
    author = models.CharField(max_length=200, blank=True, null=True)
    illustrator = models.CharField(max_length=200, blank=True, null=True)
    publisher = models.ForeignKey("Publisher", related_name="books", on_delete=models.CASCADE)
    isbn = models.CharField(max_length=200, blank=True, null=True)
    html_manuscript = models.TextField(blank=True, null=True)
    html_snippet = models.TextField(blank=True, null=True)
    publication_date = models.DateTimeField(blank=True, null=True)
    level = GradeLevelsField(default=list)
    subject = models.ManyToManyField(Subject, related_name="books", blank=True)
    subjects = models.JSONField(default=list)
    catalogue = models.CharField(max_length=100, choices=BOOK_CATALOGUES, blank=True, default="SLATE")
    categories = CategoriesField(default=list)
    keywords = models.JSONField(default=list, blank=True)
    curriculum = models.ManyToManyField(Curriculum, related_name="books", blank=True)
    curriculums = models.JSONField(default=list)
    format = models.CharField(max_length=100, blank=True, null=True)
    formats = models.JSONField(default=list)
    book_cover = models.ImageField(upload_to='book_covers/', null=True)
    status = models.CharField(choices=PUBLICATION_STATUS, default="DRAFT", blank=True, max_length=33)
    number_of_pages = models.IntegerField(blank=True, null=True)
    shelf_additions = models.JSONField(default=list)
    date_created = models.DateField(blank=True, auto_now_add=True, null=True)
    epub_file = models.FileField(upload_to="epub_files/", null=True)
    view_count = models.IntegerField(blank=True, default=0)
    snippet_file = models.FileField(upload_to="snippet_files/", null=True)

    def __str__(self):
        return self.name


class UserProfile(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    first_name = models.CharField(max_length=200)
    middle_name = models.CharField(max_length=200, null=True, blank=True)
    last_name = models.CharField(max_length=200)
    role = models.CharField(max_length=100, null=True, blank=True,choices=SCHOOL_ROLES)
    school_id = models.UUIDField(blank=True, null=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    subscription_detail = models.JSONField(default=dict)


class Publisher(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    publisher_type = models.CharField(max_length=20)
    name = models.CharField(max_length=200)
    date_of_birth = models.DateField(blank=True, null=True)
    date_of_incorporation = models.DateField(blank=True, null=True)
    country = models.CharField(max_length=100)
    state = models.CharField(max_length=100, null=True, blank=True)
    city = models.CharField(max_length=100, null=True, blank=True)
    address_line_one = models.CharField(max_length=200)
    address_line_two = models.CharField(max_length=200, blank=True, null=True)
    phone = models.CharField(max_length=20)
    users = models.ManyToManyField(User, related_name="publisher")
    publisher_photo = models.TextField(blank=True)
    keywords = models.JSONField(default=list)
    followers = models.ManyToManyField("UserProfile", related_name='following', blank=True)


    def save(self, *args, **kwargs):
        if self.publisher_photo and isinstance(self.publisher_photo, InMemoryUploadedFile):
            # If publisher_photo is a file uploaded in-memory, convert it to base64 and save as text
            self.publisher_photo = base64.b64encode(self.publisher_photo.read()).decode('utf-8')
        super().save(*args, **kwargs)


class PublisherStaff(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    first_name = models.CharField(max_length=200, blank=True, null=True)
    middle_name = models.CharField(max_length=200, blank=True, null=True)
    last_name = models.CharField(max_length=200, blank=True, null=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, blank=True, null=True)
    link_code = models.CharField(max_length=100, blank=True, null=True)
    publisher = models.ForeignKey(Publisher, on_delete=models.CASCADE, related_name="staff")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    


class PublisherProfilePage(models.Model):
    page_name = models.SlugField(max_length=255, unique=True)
    about_us = models.TextField()
    profile_image = models.ImageField(upload_to='publisher_profile_images/')
    banner_image = models.ImageField(upload_to='publisher_banner_images/')
    publisher = models.ForeignKey(Publisher, on_delete=models.CASCADE, related_name="profile_page")

    def generate_slug(self, slugable_field_name):
        # Split the field name by "__" to check for related fields
        fields = slugable_field_name.split("__")

        # If there's only one field, it's a direct attribute
        if len(fields) == 1:
            attr_value = getattr(self, fields[0])
        # If there are two fields, it's a related model's attribute
        elif len(fields) == 2:
            related_instance = getattr(self, fields[0])
            attr_value = getattr(related_instance, fields[1])
        else:
            raise ValueError("Unsupported slugable field format.")

        return slugify(attr_value)

    def save(self, *args, **kwargs):
        # Automatically create/update the slug from the publisher's name
        self.page_name = self.generate_slug("publisher__name")
        super(PublisherProfilePage, self).save(*args, **kwargs)


class BookReview(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    title = models.CharField(max_length=250, blank=True)
    review_text = models.TextField(blank=True)
    rating = models.IntegerField(blank=True)
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name="reviews")
    user = models.ForeignKey(UserProfile, on_delete=models.DO_NOTHING, related_name="reviews")
    date_created = models.DateTimeField(auto_now_add=True, blank=True, null=True)


class BookShelf(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE)
    books = models.ManyToManyField(Book)


class FavoriteShelf(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4)
    user = models.ForeignKey(UserProfile, on_delete=models.CASCADE)
    books = models.ManyToManyField(Book)