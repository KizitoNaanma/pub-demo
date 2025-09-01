import requests
from rest_framework import serializers, exceptions, status
from app.models import BookFormat, PublisherProfilePage, PublisherStaff, TimedAuthToken, UserProfile, Book, Publisher, User, Curriculum, Subject, BookReview
from django.contrib.auth import get_user_model
from django.core.exceptions import ObjectDoesNotExist
from django.utils.translation import gettext_lazy as _
import base64
from app.utils.publisher_util_functions import get_publisher_username_from_slate


class LoginSerializer(serializers.Serializer):
    slate_token = serializers.CharField()
    school = serializers.UUIDField()



class CurriculumSerializer(serializers.ModelSerializer):
    class Meta:
        model = Curriculum
        fields = ['id', 'name']

class SubjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subject
        fields = ['id', 'name']

class BookSerializer(serializers.ModelSerializer):
    curriculum = CurriculumSerializer(many=True)
    subject = SubjectSerializer(many=True)
    class Meta:
        model = Book
        fields = ["id", "name", "html_snippet", "author", "publisher", "level", "subject", "book_cover", "illustrator", "publication_date", "categories", "curriculum", "format", "primary_book_language", "number_of_pages", "short_description", "date_created", "epub_file", "snippet_file", "formats"]


class BookReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = "__all__"


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['name']


class PublisherSerializer(serializers.ModelSerializer):
    slate_token = serializers.CharField(write_only=True)  # Add a write-only field for the user's name
    photo = serializers.ImageField(write_only=True, required=False)  # Add a write-only field for the photo upload


            

    class Meta:
        model = Publisher
        fields = ['id', 'publisher_type', 'name', 'date_of_birth', 'date_of_incorporation', 'country', 'state', 'city', 'address_line_one', 'address_line_two', 'phone', 'users', 'photo', 'publisher_photo','slate_token']
        read_only_fields = ['id', 'users']

    def create(self, validated_data):
        # Extract the slate token and photo from the validated data
        slate_token = validated_data.pop('slate_token')
        photo = validated_data.pop('photo', None)

        exists, user_name = get_publisher_username_from_slate(slate_token)
        if exists:
        
            # check if a user exists with that username
            existing_user = User.objects.filter(username=user_name)
            if existing_user.exists():
                user = existing_user.first()

            else:
                # Create a new User object using the user name
                user = User.objects.create(username=user_name)
            # Add the new User object to the validated data
            # validated_data['users'] = [user]
            
            publisher = super().create(validated_data)

            # create a PublisherStaff object for the user
            PublisherStaff.objects.create(user=user, publisher=publisher)

            return publisher
        else:
            raise Exception({'message':'invalid slate token'})
    

class PublisherAddBookSerializer(serializers.Serializer):
    primary_book_language = serializers.CharField()
    book_title = serializers.CharField()
    sub_title = serializers.CharField()
    author_name = serializers.CharField()
    contributors = serializers.ListField()
    short_description = serializers.CharField()
    categories = serializers.ListField()
    keywords = serializers.ListField()
    levels = serializers.ListField()
    subjects = serializers.ListField()
    curriculums = serializers.ListField()
    format = serializers.UUIDField()
    isbn = serializers.CharField()
    publication_date = serializers.DateField()
    number_of_pages = serializers.IntegerField()
    manuscript = serializers.FileField()
    snippet = serializers.FileField()
    book_cover = serializers.FileField()
    submit_for_review = serializers.BooleanField()


class PublisherUpdateBookSerializer(serializers.Serializer):
    primary_book_language = serializers.CharField()
    book_title = serializers.CharField()
    sub_title = serializers.CharField()
    author_name = serializers.CharField()
    contributors = serializers.ListField()
    short_description = serializers.CharField()
    categories = serializers.ListField()
    keywords = serializers.ListField()
    levels = serializers.ListField()
    subjects = serializers.ListField()
    curriculums = serializers.ListField()
    format = serializers.UUIDField()
    isbn = serializers.CharField()
    publication_date = serializers.DateField()
    number_of_pages = serializers.IntegerField()
    manuscript = serializers.FileField(required=False)
    snippet = serializers.FileField(required=False)
    book_cover = serializers.FileField(required=False)
    submit_for_review = serializers.BooleanField()

class PublisherAddBookDraftSerializer(serializers.Serializer):
    primary_book_language = serializers.CharField(required=False)
    book_title = serializers.CharField()
    sub_title = serializers.CharField(required=False)
    author_name = serializers.CharField(required=False)
    contributors = serializers.ListField(required=False)
    short_description = serializers.CharField(required=False)
    categories = serializers.ListField()
    keywords = serializers.ListField(required=False)
    levels = serializers.ListField(required=False)
    subjects = serializers.ListField(required=False)
    curriculums = serializers.ListField(required=False)
    format = serializers.CharField(required=False)
    isbn = serializers.CharField(required=False)
    publication_date = serializers.DateField(required=False)
    number_of_pages = serializers.IntegerField(required=False)
    manuscript = serializers.FileField(required=False)
    snippet = serializers.FileField(required=False)
    book_cover = serializers.FileField(required=False)
    submit_for_review = serializers.BooleanField(required=False)


class PublisherDetailsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Publisher
        fields = ['id', 'publisher_type', 'name', 'date_of_birth', 'date_of_incorporation', 'country', 'state', 'city', 'address_line_one', 'address_line_two', 'phone', 'publisher_photo', 'keywords']


class CurriculumSerializer(serializers.ModelSerializer):
    class Meta:
        model = Curriculum
        fields = ['id', 'name']


class SubjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subject
        fields = ['id', 'name']


class BookFormatSerializer(serializers.ModelSerializer):

    class Meta:
        model = BookFormat
        fields = ["id", "name"]


class PublisherUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Publisher
        exclude = ['id', 'users']
    
    

class BooksDraftSerializer(serializers.ModelSerializer):

    class Meta:
        model = Book
        exclude = ["status"]


class BookReviewSerializer(serializers.ModelSerializer):

    class Meta:
        model = BookReview
        fields = "__all__"


class PublisherProfilePageSerializer(serializers.ModelSerializer):
    class Meta:
        model = PublisherProfilePage
        fields = '__all__'
        read_only_fields = ['publisher']

        def __init__(self, *args, **kwargs):
            super(PublisherProfilePageSerializer, self).__init__(*args, **kwargs)
            
            # If it's an update operation (instance is not None), make the images optional
            if self.instance:
                self.fields['profile_image'].required = False
                self.fields['banner_image'].required = False



class PublisherStaffSerializer(serializers.ModelSerializer):
    class Meta:
        model = PublisherStaff
        fields = '__all__'