import datetime
import io
import json
from typing import Any, Optional
from wsgiref.util import FileWrapper

import chardet
import requests
from decouple import config
from django.contrib.auth import get_user_model
from django.db.models import Prefetch, Q
from django.http import FileResponse, Http404, HttpResponse
from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from app.authentication import TimedAuthTokenAuthentication
from app.serializers import (
    BookReviewSerializer,
    BookSerializer,
    LoginSerializer,
    PublisherProfilePageSerializer,
    PublisherStaffSerializer,
)
from app.models import Book, BookReview, BookShelf, FavoriteShelf, Publisher, PublisherProfilePage, Subject, TimedAuthToken, UserProfile, PublisherStaff
from app.utils.util_functions import (
    add_bookshelf_addition_record,
    generate_link_code,
    is_allowed_access_to_item,
)


def detect_encoding(text: str):
    result = chardet.detect(text)
    encoding = result["encoding"]
    confidence = result["confidence"]
    return encoding, confidence


class BooksAppAuthViewSet(generics.CreateAPIView):
    def create(self, request: Request, *args: Any, **kwargs: Any):
        serializer = LoginSerializer(data=request.data)
        _ = serializer.is_valid(raise_exception=True)

        slate_token = serializer.validated_data["slate_token"]
        school_id = serializer.validated_data["school"]

        headers = {"Authorization": f"Bearer {slate_token}"}

        slate_validation_url = (
            f"{config('SLATE_BASE_URL')}/schools/books_app/school/{school_id}/verify/"
        )

        response = requests.get(slate_validation_url, headers=headers)
        if response.status_code != 200:
            return Response({"message": "Invalid email or password"}, 400)
        if response.json()["status_code"] != 200:
            return Response({"message": "Invalid Email Or Password"}, 400)

        user_data = response.json()["data"]

        User = get_user_model()

        if user_data["role"] == "student":
            # check if a user with username exists
            user_name = user_data["user_name"]

            user_instance = User.objects.filter(username=user_name)
            if not user_instance.exists():
                # create the user
                user = User.objects.create(
                    first_name=user_data["first_name"],
                    last_name=user_data["last_name"],
                    username=user_name,
                )

                # check if there is a subscription detail
                subscription_detail = user_data.get("subscription_detail", {})

                # create a user profile
                user_profile = UserProfile.objects.create(
                    first_name=user.firs_tname,
                    last_name=user.last_name,
                    middle_name=user_data["middle_name"],
                    role="STUDENT",
                    user=user,
                    school_id=school_id,
                    subscription_detail=subscription_detail,
                )

                # create an auth token
                token = TimedAuthToken.objects.create(user=user)

                return Response(
                    {
                        "message": "successfull",
                        "data": {
                            "token": token.key,
                            "username": user.username,
                            "user_profile": str(user_profile.id),
                        },
                    }
                )
            else:
                user = user_instance.first()

                # update the userprofile
                user_profile = UserProfile.objects.filter(user=user).first()
                if user_profile:
                    user_profile.first_name = user_data["first_name"]
                    user_profile.middle_name = user_data["middle_name"]
                    user_profile.last_name = user_data["last_name"]
                    user_profile.save()
                else:
                    # create a user profile
                    user_profile = UserProfile.objects.create(
                        first_name=user.first_tname,
                        last_name=user.last_name,
                        middle_name=user_data["middle_name"],
                        role="STUDENT",
                        user=user,
                        school_id=school_id,
                    )

                # create an auth token
                token = TimedAuthToken.objects.create(user=user)
                return Response(
                    {
                        "message": "successfull",
                        "data": {
                            "token": token.key,
                            "username": user.username,
                            "user_profile": str(user_profile.id),
                        },
                    }
                )

        elif user_data["role"] == "staff":
            # check if a user with username exists
            user_name = user_data["user_name"]

            user_instance = User.objects.filter(username=user_name)
            if not user_instance.exists():
                # create the user
                user = User.objects.create(
                    first_name=user_data["first_name"],
                    last_name=user_data["last_name"],
                    username=user_name,
                )

                # create a user profile
                user_profile = UserProfile.objects.create(
                    first_name=user.first_name,
                    last_name=user.last_name,
                    middle_name=user_data["middle_name"],
                    role="STAFF",
                    user=user,
                    school_id=school_id,
                )

                # create an auth token
                token = TimedAuthToken.objects.create(user=user)

                return Response(
                    {
                        "message": "successfull",
                        "data": {
                            "token": token.key,
                            "username": user.username,
                            "user_profile": str(user_profile.id),
                        },
                    }
                )
            else:
                user = user_instance.first()

                # update the userprofile
                user_profile = UserProfile.objects.filter(user=user).first()
                if user_profile:
                    user_profile.first_name = user_data["first_name"]
                    user_profile.middle_name = user_data["middle_name"]
                    user_profile.last_name = user_data["last_name"]
                    user_profile.save()
                else:
                    # create a user profile
                    user_profile = UserProfile.objects.create(
                        first_name=user.first_name,
                        last_name=user.last_name,
                        middle_name=user_data["middle_name"],
                        role="STAFF",
                        user=user,
                        school_id=school_id,
                    )

                # create an auth token
                token = TimedAuthToken.objects.create(user=user)
                return Response(
                    {
                        "message": "successfull",
                        "data": {
                            "token": token.key,
                            "username": user.username,
                            "user_profile": str(user_profile.id),
                        },
                    }
                )


class CreateBookViewSet(generics.CreateAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]
    serializer_class = BookSerializer

    def post(self, request: Request, *args: Any, **kwargs: Any):
        serializer = BookSerializer(data=request.data)
        if serializer.is_valid():
            _ = serializer.save()
            return Response({"message": "book created successfully"})
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class BookListView(generics.ListAPIView):
    queryset = Book.objects.all()
    serializer_class = BookSerializer

    def list(self, request: Request, *args: Any, **kwargs: Any):
        books = Book.objects.all()

        if request.query_params.get("curriculum"):
            books = books.filter(
                curriculums__name__icontains=request.query_params.get("curriculum")
            )

        if request.query_params.get("subject"):
            books = books.filter(
                subjects__name__icontains=request.query_params.get("subject")
            )

        if request.query_params.get("level"):
            books = books.filter(level__icontains=request.query_params.get("level"))

        if request.query_params.get("publisher"):
            books = books.filter(publisher=request.query_params.get("publisher"))

        categories = request.query_params.getlist("categories", None)

        if categories:
            category_filters = Q()
            for category in categories:
                category_filters |= Q(categories__icontains=json.dumps(category))

            books = books.filter(category_filters)

        if request.query_params.get("book_format"):
            books = books.filter(
                format__icontains=request.query_params.get("book_format")
            )

        if request.query_params.get("name"):
            books = books.filter(name__icontains=request.query_params.get("name"))

        start_date = request.query_params.get("start_date")
        end_date = request.query_params.get("end_date")
        if start_date and end_date:
            start_date = datetime.datetime.strptime(start_date, "%Y-%m-%d")
            end_date = datetime.datetime.strptime(end_date, "%Y-%m-%d")
            books = books.filter(date_created__range=[start_date, end_date])

        serializer = BookSerializer(books, many=True)

        return Response({"message": "successfull", "data": serializer.data})


# Read view
class BookFetchView(generics.RetrieveAPIView):
    queryset = Book.objects.all()
    serializer_class = BookSerializer
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request: Request, *args: Any, **kwargs: Any):
        book_instance = self.get_object()
        user_profile_instance = get_object_or_404(UserProfile, user=request.user)

        # check if the user is allowed to access the book
        if not is_allowed_access_to_item(book_instance, user_profile_instance):
            return Response(status=status.HTTP_403_FORBIDDEN)

        serializer = self.get_serializer(book_instance)
        return Response(serializer.data)


# Delete view
class BookDeleteView(generics.DestroyAPIView):
    queryset = Book.objects.all()
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def delete(self, request: Request, *args: Any, **kwargs: Any):
        instance = self.get_object()
        self.perform_destroy(instance)
        return Response(
            {"message": "book deleted successfully"}, status=status.HTTP_204_NO_CONTENT
        )


class BookUpdateView(generics.UpdateAPIView):
    queryset = Book.objects.all()
    serializer_class = BookSerializer
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def put(self, request: Request, *args: Any, **kwargs: Any):
        partial = kwargs.pop("partial", False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        _ = serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)

        return Response(serializer.data, status=status.HTTP_200_OK)


class GetSubjectView(generics.RetrieveAPIView):
    def get(self, request: Request, subject: Optional[str] = None):
        subject_instance = get_object_or_404(Subject, id=subject)

        subject_data = {
            "id": str(subject_instance.id),
            "name": str(subject_instance.name),
        }

        return Response({"message": "successfull", "data": subject_data})


class BookReviewCreationView(generics.CreateAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]
    serializer_class = BookReviewSerializer

    def post(self, request: Request, *args: Any, **kwargs: Any):
        serializer = BookReviewSerializer(data=request.data)

        _ = serializer.is_valid(raise_exception=True)

        _ = serializer.save()

        return Response({"message": "review submitted successfully"}, 200)


class BookReviewsListView(generics.ListAPIView):
    serializer_class = BookReviewSerializer

    def list(self, request: Request, book: Optional[str] = None):
        reviews = BookReview.objects.filter(book=book)

        serializer = BookReviewSerializer(reviews, many=True)

        return Response({"message": "successfull", "data": serializer.data}, 200)


class AddToBookShelfView(generics.RetrieveAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request: Request, book: Optional[str] = None):
        user_profile = get_object_or_404(UserProfile, user=request.user)

        book_instance = get_object_or_404(Book, id=book)

        # the the user has a book shelf, add the book to it.
        user_book_shelf = BookShelf.objects.filter(user=user_profile).first()

        if user_book_shelf:
            # if the user already has the book in their shelf, return
            if book_instance in user_book_shelf.books.all():
                return Response({"message": "Book already in shelf"}, 400)

            # add the book
            user_book_shelf.first().books.add(book_instance)
            user_book_shelf.first().save()
            add_bookshelf_addition_record(book_instance, user_profile)

        else:
            # create a book shelf for the user and add the book
            user_book_shelf = BookShelf.objects.create(user=user_profile)
            user_book_shelf.books.add(book_instance)
            user_book_shelf.save()
            add_bookshelf_addition_record(book_instance, user_profile)

        return Response({"message": "book successfully added to shelf"}, 200)


class FetchBooksFromShelfView(generics.RetrieveAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]
    serializer_class = BookSerializer

    def get(self, request: Request, *args: Any, **kwargs: Any):
        # get the users books from the bookshelf
        user_profile = get_object_or_404(UserProfile, user=request.user)
        shelf = get_object_or_404(BookShelf, user=user_profile)

        books = shelf.books.all()

        if request.query_params.get("curriculum"):
            books = books.filter(
                curriculum__name__icontains=request.query_params.get("curriculum")
            )

        if request.query_params.get("subject"):
            books = books.filter(
                subject__name__icontains=request.query_params.get("subject")
            )

        if request.query_params.get("level"):
            books = books.filter(level__icontains=request.query_params.get("level"))

        categories = request.query_params.getlist("categories", None)
        if categories:
            category_filters = Q()
            for category in categories:
                category_filters |= Q(categories__icontains=json.dumps(category))

            books = books.filter(category_filters)

        if request.query_params.get("book_format"):
            books = books.filter(
                format__icontains=request.query_params.get("book_format")
            )

        if request.query_params.get("name"):
            books = books.filter(name__icontains=request.query_params.get("name"))

        start_date = request.query_params.get("start_date")
        end_date = request.query_params.get("end_date")
        if start_date and end_date:
            start_date = datetime.datetime.strptime(start_date, "%Y-%m-%d")
            end_date = datetime.datetime.strptime(end_date, "%Y-%m-%d")
            books = books.filter(publication_date__range=[start_date, end_date])

        serializer = BookSerializer(books, many=True)

        return Response({"message": "successfull", "data": serializer.data}, 200)


class FetchMoreBooksFromAuthorView(generics.RetrieveAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]
    serializer_class = BookSerializer

    def get(self, request: Request, book: Optional[str] = None):
        book_instance = Book.objects.filter(id=book).first()
        if not book_instance:
            return Response({"message": "book does not exist"}, 400)

        author_name = book_instance.author

        # get the books with the same author name
        books = Book.objects.filter(author__icontains=author_name).exclude(
            id=book
        )

        serializer = BookSerializer(books, many=True)

        return Response({"message": "successfull", "data": serializer.data}, 200)


class FetchRelatedBooks(generics.RetrieveAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]
    serializer_class = BookSerializer

    def get(self, request: Request, book: Optional[str] = None):
        book_instance = Book.objects.filter(id=book).first()
        if not book_instance:
            return Response({"message": "book does not exist"})

        # get related books
        related_books = (
            Book.objects.filter(
                Q(subject__in=book_instance.subject.all())
                | Q(categories__in=book_instance.categories)
                | Q(name=book_instance.name)
            )
            .exclude(id=book_instance.id)
            .distinct()
        )

        serializer = BookSerializer(related_books, many=True)

        return Response({"message": "successfull", "data": serializer.data}, 200)


class AddToFavoriteShelfView(generics.RetrieveAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request: Request, book: Optional[str] = None):
        user_profile = get_object_or_404(UserProfile, user=request.user)

        book_instance = get_object_or_404(Book, id=book)

        # the the user has a book shelf, add the book to it.
        user_favorite_shelf = FavoriteShelf.objects.filter(user=user_profile).first()

        if user_favorite_shelf:
            # if the user already has the book in their shelf, return
            if book_instance in user_favorite_shelf.books.all():
                return Response({"message": "Book already in favorites"}, 400)

            # add the book
            user_favorite_shelf.first().books.add(book_instance)
            user_favorite_shelf.first().save()

            # add the book in the users book shelf
            user_book_shelf = BookShelf.objects.filter(user=user_profile).first()
            if not user_book_shelf:
                user_book_shelf = BookShelf.objects.create(user=user_profile)
                user_book_shelf.books.add(book_instance)
                user_book_shelf.save()
            else:
                if book_instance in user_book_shelf.books.all():
                    user_book_shelf.books.add(book_instance)
                    user_book_shelf.save()

        else:
            # create a favorite shelf for the user and add the book
            user_favorite_shelf = FavoriteShelf.objects.create(user=user_profile)
            user_favorite_shelf.books.add(book_instance)
            user_favorite_shelf.save()

            # add the book in the users book shelf
            user_book_shelf = BookShelf.objects.filter(user=user_profile).first()
            if not user_book_shelf:
                user_book_shelf = BookShelf.objects.create(user=user_profile)
                user_book_shelf.books.add(book_instance)
                user_book_shelf.save()
            else:
                if book_instance in user_book_shelf.books.all():
                    user_book_shelf.books.add(book_instance)
                    user_book_shelf.save()

        return Response({"message": "book successfully added to favorites"}, 200)


class FetchBooksFromFavoritesView(generics.RetrieveAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]
    serializer_class = BookSerializer

    def get(self, request: Request, *args: Any, **kwargs: Any):
        # get the users books from the bookshelf
        user_profile = UserProfile.objects.filter(user=request.user)
        if user_profile.exists() is False:
            return Response({"message": "you do not have a reader profile"}, 400)

        user_profile = user_profile.first()

        shelf = FavoriteShelf.objects.filter(user=user_profile).first()
        if not shelf:
            return Response({"message": "you do not have any favorites"})

        books = shelf.books.all()

        if request.query_params.get("curriculum"):
            books = books.filter(
                curriculum__name__icontains=request.query_params.get("curriculum")
            )

        if request.query_params.get("subject"):
            books = books.filter(
                subject__name__icontains=request.query_params.get("subject")
            )

        if request.query_params.get("level"):
            books = books.filter(level__icontains=request.query_params.get("level"))

        categories = request.query_params.getlist("categories", None)
        if categories:
            category_filters = Q()
            for category in categories:
                category_filters |= Q(categories__icontains=json.dumps(category))

            books = books.filter(category_filters)

        if request.query_params.get("book_format"):
            books = books.filter(
                format__icontains=request.query_params.get("book_format")
            )

        if request.query_params.get("name"):
            books = books.filter(name__icontains=request.query_params.get("name"))

        start_date = request.query_params.get("start_date")
        end_date = request.query_params.get("end_date")
        if start_date and end_date:
            start_date = datetime.datetime.strptime(start_date, "%Y-%m-%d")
            end_date = datetime.datetime.strptime(end_date, "%Y-%m-%d")
            books = books.filter(publication_date__range=[start_date, end_date])

        serializer = BookSerializer(books, many=True)

        return Response({"message": "successfull", "data": serializer.data}, 200)


class DownLoadBookEPUB(generics.RetrieveAPIView):
    def get(self, request: Request, book: Optional[str] = None):
        # get the book
        book_instance = Book.objects.filter(id=book).first()
        if not book_instance:
            return Response({"message": "book does not exist"}, 400)

        # get the file object and return it
        book_file = book_instance.epub_file
        if book_file:
            file_path = book_file.path
            # with open(file_path, 'rb') as file:
            #         response = FileResponse(io.BytesIO(file.read()))
            #         response['Content-Disposition'] = f'attachment; filename="{book_instance.name}"'
            #         # increase view count
            #         book_instance.view_count += book_instance.view_count
            #         book_instance.save()
            #         return response
            file_wrapper = FileWrapper(open(file_path, "rb"))
            response = HttpResponse(file_wrapper, content_type="application/epub+zip")
            response["Content-Disposition"] = f'attachment; filename="{book_file.name}"'
            book_instance.view_count += 1  # Increment the view count
            book_instance.save()
            return response


class IsPublisherOrReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow publishers to edit their profile page.
    """

    def has_object_permission(self, request: Request, view: Any, obj: Any):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user in obj.publisher.users.all()


class PublisherProfilePageListCreate(APIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsPublisherOrReadOnly]

    def get_publisher(self, request: Request):
        try:
            return Publisher.objects.get(users=request.user)
        except Publisher.DoesNotExist:
            raise Http404

    def get(self, request: Request):
        profiles = PublisherProfilePage.objects.all()
        serializer = PublisherProfilePageSerializer(profiles, many=True)
        return Response(serializer.data)

    def post(self, request: Request):
        serializer = PublisherProfilePageSerializer(data=request.data)
        if serializer.is_valid():
            # Assuming the Publisher model has a OneToOne relationship with User.
            serializer.save(publisher=self.get_publisher(request))
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class PublisherProfilePageRetrieveUpdateDestroy(APIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsPublisherOrReadOnly]

    def get_object(self, slug: str):
        try:
            return PublisherProfilePage.objects.get(page_name=slug)
        except PublisherProfilePage.DoesNotExist:
            raise Http404

    def get_publisher(self, request: Request):
        try:
            return Publisher.objects.get(users=request.user)
        except Publisher.DoesNotExist:
            raise Http404

    def get(self, request: Request, slug: str):
        profile = self.get_object(slug)
        serializer = PublisherProfilePageSerializer(profile)
        return Response(serializer.data)

    def put(self, request: Request, slug: str):
        profile = self.get_object(slug)
        self.check_object_permissions(request, profile)
        data = request.data.copy()
        if "banner_image" not in data:
            data["banner_image"] = profile.banner_image
        if "profile_image" not in data:
            data["profile_image"] = profile.profile_image
        serializer = PublisherProfilePageSerializer(profile, data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request: Request, slug: str):
        profile = self.get_object(slug)
        self.check_object_permissions(request, profile)
        _ = profile.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class PublisherProfilePageRetrieveView(generics.RetrieveAPIView):
    queryset = PublisherProfilePage.objects.all()
    serializer_class = PublisherProfilePageSerializer
    lookup_field = "publisher__id"
    lookup_url_kwarg = "publisher_id"

    def retrieve(self, request: Request, *args: Any, **kwargs: Any):
        try:
            instance = self.get_object()
            serializer = self.get_serializer(instance)
            return Response(serializer.data)
        except PublisherProfilePage.DoesNotExist:
            return Response(
                {"detail": "Profile page does not exist for the given publisher."},
                status=status.HTTP_400_BAD_REQUEST,
            )


class FollowPublisherView(generics.CreateAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def create(self, request: Request, pk: Optional[str] = None):
        publisher = get_object_or_404(Publisher, id=pk)
        user_profile = get_object_or_404(UserProfile, user=request.user)
        if user_profile in publisher.followers.all():
            return Response({"message": "already following publisher"}, 400)
        publisher.followers.add(user_profile)
        return Response({"status": "following"})


class UnfollowPublisherView(generics.DestroyAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def destroy(self, request: Request, pk: Optional[str] = None):
        publisher = get_object_or_404(Publisher, id=pk)
        user_profile = get_object_or_404(UserProfile, user=request.user)
        publisher.followers.remove(user_profile)
        return Response({"status": "unfollowed"})


class UserGetPublishers(generics.RetrieveAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request: Request, *args: Any, **kwargs: Any):
        # this viewset gets all the publishers on the platform, and indicates which ones the user is following
        all_publishers = Publisher.objects.all()

        user_profile = get_object_or_404(UserProfile, user=request.user)

        followed_publishers_by_user = user_profile.following.all()

        publishers_list = []
        for publisher in all_publishers:
            publishers_list.append(
                {
                    "id": publisher.id,
                    "name": publisher.name,
                    "follow_status": publisher in followed_publishers_by_user,
                    "publisher_image": publisher.publisher_photo,
                    "publisher_page_name": publisher.profile_page.first().page_name
                    if publisher.profile_page.exists()
                    else None,
                }
            )

        return Response({"data": publishers_list}, 200)


class GetPublishersView(generics.ListAPIView):
    def get(self, request: Request, *args: Any, **kwargs: Any):
        all_publishers = Publisher.objects.all().prefetch_related(
            Prefetch("profile_page", queryset=PublisherProfilePage.objects.all())
        )

        user_profile = None
        followed_publishers = set()
        if request.user.is_authenticated:
            user_profile = get_object_or_404(UserProfile, user=request.user)
            followed_publishers = set(
                user_profile.following.values_list("id", flat=True)
            )

        publishers_list = []
        for publisher in all_publishers:
            publishers_list.append(
                {
                    "id": publisher.id,
                    "name": publisher.name,
                    "publisher_image": None,
                    "follow_status": publisher.id in followed_publishers,
                    "publisher_page_name": publisher.profile_page.first().page_name
                    if publisher.profile_page.exists()
                    else None,
                    "about_us": publisher.profile_page.first().about_us
                    if publisher.profile_page.exists()
                    else None,
                }
            )

        return Response({"data": publishers_list}, status=status.HTTP_200_OK)


class AdminPublishBookView(generics.CreateAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request: Request, book_id: Optional[str] = None):
        # fetch the book
        book_instance = get_object_or_404(Book, id=book_id)

        # check if the book is already published
        if book_instance.status == "PUBLISHED":
            return Response({"message": "book already published"}, 400)

        book_instance.status = "PUBLISHED"
        book_instance.save()

        return Response(
            {"message": "book published successfully"}, status=status.HTTP_201_CREATED
        )


class AdminUnpublishBookView(generics.CreateAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request: Request, book_id: Optional[str] = None):
        # fetch the book
        book_instance = get_object_or_404(Book, id=book_id)

        # check if the book is already published
        if book_instance.status == "DRAFT":
            return Response({"message": "book already unpublished"}, 400)

        book_instance.status = "DRAFT"
        book_instance.save()

        return Response(
            {"message": "book unpublished successfully"}, status=status.HTTP_201_CREATED
        )


class AdminRejectBookView(generics.CreateAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request: Request, book_id: Optional[str] = None):
        # fetch the book
        book_instance = get_object_or_404(Book, id=book_id)

        # check if the book is already published
        if book_instance.status == "REJECTED":
            return Response({"message": "book already rejected"}, 400)

        book_instance.status = "REJECTED"
        book_instance.save()

        return Response(
            {"message": "book rejected successfully"}, status=status.HTTP_201_CREATED
        )


class UserGetBookManuscriptView(generics.RetrieveAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request: Request, book_id: Optional[str] = None):
        # fetch the book
        book_instance = get_object_or_404(Book, id=book_id)

        # get the epub file
        manuscript = book_instance.epub_file

        if manuscript:
            # open the file and read the content
            file_path = manuscript.path
            with open(file_path, "rb") as file:
                response = FileResponse(io.BytesIO(file.read()))
                response["Content-Disposition"] = (
                    f'attachment; filename="{book_instance.name}"'
                )
                return response


class AdminGetManuscriptView(generics.RetrieveAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request: Request, book_id: Optional[str] = None):
        # fetch the book
        book_instance = Book.objects.filter(id=book_id).first()
        if not book_instance:
            return Response({"message": "book does not exist"}, 400)

        # get the manuscript file
        manuscript = book_instance.epub_file

        if manuscript:
            file_path = manuscript.path
            with open(file_path, "rb") as file:
                response = FileResponse(io.BytesIO(file.read()))
                response["Content-Disposition"] = (
                    f'attachment; filename="{book_instance.name}"'
                )
                return response


class UserGetSnippetView(generics.RetrieveAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request: Request, book_id: Optional[str] = None):
        # fetch the book
        book_instance = get_object_or_404(Book, id=book_id)

        # get the snippet file
        snippet = book_instance.snippet_file

        # return the snippet file epub as a file response

        if snippet:
            file_path = snippet.path
            with open(file_path, "rb") as file:
                response = FileResponse(io.BytesIO(file.read()))
                response["Content-Disposition"] = (
                    f'attachment; filename="{book_instance.name}"'
                )
                return response


class AdminGetSnippetView(generics.RetrieveAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request: Request, book_id: Optional[str] = None):
        # fetch the book
        book_instance = get_object_or_404(Book, id=book_id)

        # get the manuscript text
        snippet = book_instance.snippet_file

        if snippet:
            file_path = snippet.path
            with open(file_path, "rb") as file:
                response = FileResponse(io.BytesIO(file.read()))
                response["Content-Disposition"] = (
                    f'attachment; filename="{book_instance.name}"'
                )
                return response


class PublisherStaffListCreateView(generics.ListCreateAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]
    serializer_class = PublisherStaffSerializer

    def get(self, request: Request, pk: Optional[str] = None):
        publisher_instance = get_object_or_404(Publisher, id=pk)
        staff = publisher_instance.users.all()
        serializer = PublisherStaffSerializer(staff, many=True)
        return Response(serializer.data)

    def post(self, request: Request, publisher: Optional[str] = None):
        publisher_instance = get_object_or_404(Publisher, id=publisher)
        serializer = PublisherStaffSerializer(data=request.data)
        _ = serializer.is_valid(raise_exception=True)

        publisher_staff = PublisherStaff.objects.create(
            user=serializer.validated_data["user"]
            if serializer.validated_data.get("user")
            else None,
            publisher=publisher_instance,
            link_code=generate_link_code(),
            first_name=serializer.validated_data["first_name"],
            last_name=serializer.validated_data["last_name"],
            middle_name=serializer.validated_data["middle_name"],
        )

        return Response(
            {
                "message": "staff added successfully",
                "id": str(publisher_staff.id),
            },
            200,
        )


class PublisherStaffRetrieveUpdateDestroyView(generics.RetrieveUpdateDestroyAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]
    serializer_class = PublisherStaffSerializer

    def get_object(self, publisher: Any, staff: Any):
        try:
            return PublisherStaff.objects.get(publisher=publisher, id=staff)
        except PublisherStaff.DoesNotExist:
            raise Http404

    def get(self, request: Request, publisher: Any, staff: Any):
        staff_instance = self.get_object(publisher, staff)
        serializer = PublisherStaffSerializer(staff_instance)
        return Response(serializer.data)

    def put(self, request: Request, publisher: Any, staff: Any):
        staff_instance = self.get_object(publisher, staff)
        serializer = PublisherStaffSerializer(staff_instance, data=request.data)
        _ = serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request: Request, publisher: Any, staff: Any):
        staff_instance = self.get_object(publisher, staff)
        _ = staff_instance.delete()
        return Response({"message": "staff deleted successfully"}, 200)


class LinkPublisherStaffView(generics.UpdateAPIView):
    """
    Link a publisher staff instance to a user instance via a link code
    """

    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def put(self, request: Request, link_code: Any):
        staff_instance = get_object_or_404(PublisherStaff, link_code=link_code)
        user_instance = request.user
        staff_instance.user = user_instance
        staff_instance.save()
        return Response({"message": "staff linked successfully"}, 200)

