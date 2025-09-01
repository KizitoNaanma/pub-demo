from datetime import datetime
import json
from pprint import pprint
import random
from django.shortcuts import get_object_or_404
from rest_framework import status, generics
from rest_framework.response import Response
from rest_framework.views import APIView
from app.serializers import *
from app.models import BookFormat, BookShelf, Publisher, Book, User, Curriculum, Subject
from app.utils.publisher_util_functions import *
from rest_framework.permissions import IsAuthenticated
from app.authentication import TimedAuthTokenAuthentication
from uuid import UUID
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.pagination import LimitOffsetPagination
from statistics import mean
from django.db.models import Q

from app.utils.util_functions import get_date_strings




class PublisherCreateView(generics.CreateAPIView):
    def post(self, request):
        serializer = PublisherSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        

class PublisherDetailsView(generics.RetrieveAPIView):
    queryset = Publisher.objects.all()
    def get(self, request, id):
        try:
            publisher = Publisher.objects.get(id=id)
        except Publisher.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)
        
        serializer = PublisherDetailsSerializer(publisher)
        return Response(serializer.data)
    
    
class PublisherDetailsBySlateTokenView(generics.RetrieveAPIView):
    queryset = Publisher.objects.all()
    def get(self, request, token):

        
        publisher_exists, user_name = get_publisher_username_from_slate(token)
        if not publisher_exists:
            return Response({"message":user_name}, 400)
        
        # get the user with the username
        user = User.objects.filter(username=user_name)

        if user.exists() == False:
            return Response({
                "message":"publisher account with given token does not exist"
            }, 200)
        
        user = user.first()

        # fetch the publishers 
        publishers = Publisher.objects.filter(users=user)

        if publishers.exists()  == False:
            return Response({"message":"no publisher account exists for user"})
        
        serializer = PublisherDetailsSerializer(publishers, many=True)
        return Response(serializer.data)



        

class AddUserToPublisherView(generics.CreateAPIView):
    serializer_class = UserSerializer

    def post(self, request, *args, **kwargs):
        publisher = Publisher.objects.get(id=kwargs['pk'])
        user_serializer = self.get_serializer(data=request.data)
        if user_serializer.is_valid():
            user = user_serializer.save()
            publisher.users.add(user)
            publisher_serializer = PublisherSerializer(publisher)
            return Response(publisher_serializer.data)
        else:
            return Response(user_serializer.errors, status=400)


class PublisherAddBookView(generics.CreateAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]


    def post(self, request, *args, **kwargs):
        
        serializer = PublisherAddBookSerializer(data=request.data)

        serializer.is_valid(raise_exception=True)

        primary_book_language = serializer.validated_data["primary_book_language"]
        book_title = serializer.validated_data["book_title"]
        sub_title = serializer.validated_data["sub_title"]
        author_name = serializer.validated_data["author_name"]
        contributors = serializer.validated_data["contributors"]
        short_description = serializer.validated_data["short_description"]
        categories = serializer.validated_data["categories"]
        keywords = serializer.validated_data["keywords"]
        levels = serializer.validated_data["levels"]
        subjects = serializer.validated_data["subjects"]
        curriculums = serializer.validated_data["curriculums"]
        book_format = serializer.validated_data["format"]
        isbn = serializer.validated_data["isbn"]
        publication_date = serializer.validated_data["publication_date"]
        number_of_pages = serializer.validated_data["number_of_pages"]
        manuscript_file = request.FILES.get("manuscript")
        snippet_file = request.FILES.get("snippet")
        book_cover = request.FILES.get("book_cover")
        submit_for_review = serializer.validated_data["submit_for_review"]

        # book_cover = base64.b64encode(book_cover.read()).decode('utf-8')

        # manuscript_html_text = convert_file_to_html_text(manuscript_file)
        # snippet_html_text = convert_file_to_html_text(snippet_file)

        publisher = get_publisher(request.user)
        if not publisher:
            return Response({
                "message":"you do not have a publisher account"
            })
        
        # make curriculums and subjects objects

        new_curriculums = []
        new_subjects = []

        for cur in curriculums:
            cur_instance = Curriculum.objects.get(id=cur)
            data_object = {"id":str(cur_instance.id), "name":cur_instance.name}
            new_curriculums.append(data_object)

        for subj in subjects:
            subj_instance = Subject.objects.get(id=subj)
            data_object = {"id":str(subj_instance.id), "name":subj_instance.name}
            new_subjects.append(data_object)

        # format fetch
        format_instance = BookFormat.objects.get(id=book_format)
        format_data = {'id':str(format_instance.id),"name":format_instance.name}

        format_list = [format_data]


        book_instance = Book.objects.create(
            primary_book_language = primary_book_language,
            name = book_title,
            subtitle = sub_title,
            contributors = contributors,
            short_description = short_description,
            author = author_name,
            publisher = publisher,
            isbn = isbn,
            # html_manuscript = manuscript_html_text,
            # html_snippet = snippet_html_text,
            publication_date = publication_date,
            level = levels,
            categories = categories,
            keywords = keywords,
            format = book_format,
            book_cover = book_cover,
            number_of_pages = number_of_pages,
            status = "AWAITING_APPROVAL" if submit_for_review else "DRAFT",
            catalogue = "SLATE",
            curriculums = new_curriculums,
            subjects = new_subjects,
            formats = format_list,
            epub_file = manuscript_file,
            snippet_file = snippet_file,
        )

        # add the book keywords to publsiher keywords
        publisher_keywords = publisher.keywords
        book_keywords = keywords

        for key_word in book_keywords:
            if key_word not in publisher_keywords:
                publisher_keywords.append(key_word)
        publisher.keywords = publisher_keywords
        publisher.save()

        # if len(curriculums) > 1:
        #     for _curr in curriculums:
        #         _curr = UUID(_curr)
        #         print(_curr)
        #         book_instance.curriculum.add(str(_curr))
        #     book_instance.save()
        # else:
        #     _curr = curriculums[0]
        #     _curr = UUID(_curr)
        #     print(_curr)
        #     book_instance.curriculum.add(str(_curr))
        #     book_instance.save()
            

        # for subject in subjects:
        #     subject = UUID(subject)
        #     book_instance.subject.add(str(subject))
        #     book_instance.save()


        return Response({"message":"successfull"},200)


class CurriculumListApiView(generics.ListAPIView):
    serializer_class = CurriculumSerializer
    queryset = Curriculum.objects.all()


class SubjectListAPIView(generics.ListAPIView):
    serializer_class = SubjectSerializer
    queryset = Subject.objects.all()


class BookFormatListAPIView(generics.ListAPIView):
    serializer_class = BookFormatSerializer
    queryset = BookFormat.objects.all()


class PublisherLoginViewSet(generics.CreateAPIView):
    def create(self, request, *args, **kwargs):
        
        slate_token = request.data.get("slate_token", None)
        if not slate_token:
            return Response({"message":"please submit slate token"})
        
        successful, username = get_publisher_username_from_slate(slate_token)
        if not successful:
            return Response({"message":username}, 400)

        user_instance = User.objects.filter(username=username)
        if user_instance.exists() == False:
            return Response({
                "message": "publisher account with username does not exist"
            }, 200)
        
        user_instance = user_instance.first()

        #  get publishers attached to user

        # get publisher staff
        all_user_staff_objects = PublisherStaff.objects.filter(user=user_instance)
        publishers = [staff.publisher for staff in all_user_staff_objects]

        # list of dicts with publisher ids and names
        publisher_ids_list = []
        for publisher in publishers:
            publisher_ids_list.append({"id":str(publisher.id), "name":publisher.name})
        # create an auth token
        token = TimedAuthToken.objects.create(user=user_instance)

        return Response({
            "message": "successfull",
            "data":{
            "token": token.key,
            "username": user_instance.username,
            "publisher_ids": publisher_ids_list
            }
        })
    
class PublisherBookListView(generics.ListAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def list(self, request):
        publisher_instance = get_publisher(request.user)

        books = Book.objects.filter(publisher=publisher_instance)
        if request.query_params.get("name", None):
            name_param = request.query_params['name']
            books = books.filter(name__icontains=name_param)

        status_param = request.query_params.get("status", None)
        if status_param:
            books = books.filter(status=status_param)

        response_data = {}
        response_data["message"] = "successfull"

        books = self.paginate_queryset(books)


        books_data = []

        for book in books:
            all_ratings = [review.rating for review in BookReview.objects.filter(book=book)]
            average_rating = mean(all_ratings) if len(all_ratings) > 0 else None

            _book = {
              "illustrator":book.illustrator,
              "publication_date": book.publication_date,
              "id": str(book.id),
              "level": book.level,
              "publisher": str(book.publisher.id),
              "subjects":book.subjects,
              "author": book.author,
              "categories":book.categories,
              "book_cover":book.book_cover.url if book.book_cover else None,
              "name": book.name,
              "status": book.status,
              "average_rating": average_rating,
              "description": book.short_description,
              "date_created": str(book.date_created),
            }
            
            books_data.append(_book)
        
        return self.get_paginated_response(books_data)
        
    
class PublisherGetBookView(generics.RetrieveAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request, book):

        publisher_instance = get_publisher(request.user)

        book_instance = get_object_or_404(Book, id=book)

        if book_instance.publisher != publisher_instance:
            return Response({"message":"you are not a publisher of this book"}, 400)
        

        response_data = {
            "id": str(book_instance.id),
            "name": book_instance.name,
            "subtitle": book_instance.subtitle,
            "keywords": book_instance.keywords,
            "isbn": book_instance.isbn,
            "contributors": book_instance.contributors,
            "author": book_instance.author,
            "about": book_instance.short_description,
            "primary_language": book_instance.primary_book_language,
            "curriculum": book_instance.curriculums,
            "subjects": book_instance.subjects,
            "level": book_instance.level,
            "category": book_instance.categories,
            "format": book_instance.format,
            "formats": book_instance.formats,
            "published": book_instance.publication_date,
            "number_of_pages": book_instance.number_of_pages,
            "cover": book_instance.book_cover.url if book_instance.book_cover else None,
            "description": book_instance.short_description,
            "status": book_instance.status,
        }

        return Response(response_data, 200)
        

class PublisherUpdateBookView(generics.CreateAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def create(self, request, book):

        # get the book instance 
        book_instance = get_object_or_404(Book, id=book)

        # get the publisher 
        publisher_instance = get_publisher(request.user)

        if book_instance.publisher != publisher_instance:
            return Response({
                "message":"you do not have permission to edit this book"
            }, 400)
        

        serializer = PublisherUpdateBookSerializer(data=request.data)

        serializer.is_valid(raise_exception=True)

        primary_book_language = serializer.validated_data["primary_book_language"]
        book_title = serializer.validated_data["book_title"]
        sub_title = serializer.validated_data["sub_title"]
        author_name = serializer.validated_data["author_name"]
        contributors = serializer.validated_data["contributors"]
        short_description = serializer.validated_data["short_description"]
        categories = serializer.validated_data["categories"]
        keywords = serializer.validated_data["keywords"]
        levels = serializer.validated_data["levels"]
        subjects = serializer.validated_data["subjects"]
        curriculums = serializer.validated_data["curriculums"]
        book_format = serializer.validated_data["format"]
        isbn = serializer.validated_data["isbn"]
        publication_date = serializer.validated_data["publication_date"]
        number_of_pages = serializer.validated_data["number_of_pages"]
        manuscript_file = request.FILES.get("manuscript", None)
        snippet_file = request.FILES.get("snippet", None)
        book_cover = request.FILES.get("book_cover", None)
        submit_for_review = serializer.validated_data["submit_for_review"]

        # book_cover = base64.b64encode(book_cover.read()).decode('utf-8')

        manuscript_html_text = convert_file_to_html_text(manuscript_file)
        snippet_html_text = convert_file_to_html_text(snippet_file)

        publisher = get_publisher(request.user)

        book_instance.primary_book_language = primary_book_language
        book_instance.name = book_title
        book_instance.subtitle = sub_title
        book_instance.author = author_name
        book_instance.contributors = contributors
        book_instance.short_description = short_description
        book_instance.keywords = keywords
        book_instance.format = book_format
        book_instance.isbn = isbn
        book_instance.publication_date = publication_date
        book_instance.number_of_pages = number_of_pages
        # book_instance.html_manuscript = manuscript_html_text
        # book_instance.html_snippet = snippet_html_text
        book_instance.status = "AWAITING_APPROVAL" if submit_for_review else "DRAFT"
        book_instance.categories = categories
        book_instance.level = levels
        book_instance.epub_file = manuscript_file if manuscript_file else book_instance.epub_file
        book_instance.snippet_file = snippet_file if snippet_file else book_instance.snippet_file
        book_instance.book_cover = book_cover if book_cover else book_instance.book_cover


        if subjects is not None:
            # subjects_instances = Subject.objects.filter(id__in=subjects)
            book_instance.subjects = subjects

        if curriculums is not None:
            # curriculum_instances = Curriculum.objects.filter(id__in=curriculums)
            book_instance.curriculums = curriculums
        
        book_instance.save()

        return Response({
            "message":"updated successfully"
        }, 200)


class PublisherReadBookView(generics.RetrieveAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request, book):

        # get the publisher
        publisher_instance = get_publisher(request.user)

        # get the book 
        book_instance = get_object_or_404(Book, id=book)

        if publisher_instance != book_instance.publisher:
            return Response({
                "message": "you do not have access to this book"
            }, 400)
        
        return Response({
            "message":"successfull",
            "boook_content": book_instance.epub_file
        }, 200)
        

class PublisherUpdateAPIView(generics.UpdateAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    queryset = Publisher.objects.all()
    serializer_class = PublisherUpdateSerializer



class PublisherAddBookDraftView(generics.CreateAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]


    def post(self, request, *args, **kwargs):
        
        serializer = PublisherAddBookDraftSerializer(data=request.data)

        serializer.is_valid(raise_exception=True)

        primary_book_language = serializer.validated_data.get("primary_book_language")
        book_title = serializer.validated_data.get("book_title")
        sub_title = serializer.validated_data.get("sub_title")
        author_name = serializer.validated_data.get("author_name")
        contributors = serializer.validated_data.get("contributors")
        short_description = serializer.validated_data.get("short_description")
        categories = serializer.validated_data.get("categories")
        keywords = serializer.validated_data.get("keywords")
        levels = serializer.validated_data.get("levels")
        subjects = serializer.validated_data.get("subjects")
        curriculums = serializer.validated_data.get("curriculums")
        book_format = serializer.validated_data.get("format")
        isbn = serializer.validated_data.get("isbn")
        publication_date = serializer.validated_data.get("publication_date")
        number_of_pages = serializer.validated_data.get("number_of_pages")
        manuscript_file = request.FILES.get("manuscript")
        snippet_file = request.FILES.get("snippet")
        book_cover = request.FILES.get("book_cover")
        submit_for_review = serializer.validated_data.get("submit_for_review")

        book_cover = base64.b64encode(book_cover.read()).decode('utf-8')

        manuscript_html_text = convert_file_to_html_text(manuscript_file) if manuscript_file else None
        snippet_html_text = convert_file_to_html_text(snippet_file) if snippet_file else None

        publisher = get_publisher(request.user)
        if not publisher:
            return Response({
                "message":"you do not have a publisher account"
            })

        book_instance = Book.objects.create(
            primary_book_language = primary_book_language,
            name = book_title,
            subtitle = sub_title,
            contributors = contributors,
            short_description = short_description,
            author = author_name,
            publisher = publisher,
            isbn = isbn,
            # html_manuscript = manuscript_html_text,
            # html_snippet = snippet_html_text,
            publication_date = publication_date,
            level = levels,
            categories = categories,
            keywords = keywords,
            format = book_format,
            book_cover = book_cover,
            number_of_pages = number_of_pages,
            status = "DRAFT",
            curriculums = curriculums,
            subjects = subjects,
            epub_file = manuscript_file,
            snippet_file = snippet_file,
        )
        # if curriculums:
        #     if len(curriculums) > 1:
        #         for _curr in curriculums:
        #             _curr = UUID(_curr)
        #             print(_curr)
        #             book_instance.curriculum.add(str(_curr))
        #         book_instance.save()
        #     else:
        #         _curr = curriculums[0]
        #         _curr = UUID(_curr)
        #         print(_curr)
        #         book_instance.curriculum.add(str(_curr))
        #         book_instance.save()
                
        # if subjects:
        #     for subject in subjects:
        #         subject = UUID(subject)
        #         book_instance.subject.add(str(subject))
        #         book_instance.save()

        return Response({"message":"successfull"},200)



class PublisherBookShelfStatsView(generics.RetrieveAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):

        # get the publisher
        publisher_instance = get_publisher(request.user)

        # get the publishers books
        books = Book.objects.filter(publisher=publisher_instance)

        return_data = []

        for book in books:
            number_of_bookshelf_adds = BookShelf.objects.filter(books=book).count()
            book_data = {}
            book_data['book_id'] = str(book.id)
            book_data['book_name'] = book.name
            book_data['author_name'] = book.author
            book_data['number_of_book_shelf_adds'] = number_of_bookshelf_adds

            return_data.append(book_data)

        return Response({
            "message":"successfull",
            "data": return_data
        },200)
    

class PublisherGetBookShelfAdditionRecords(generics.RetrieveAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # get the publisher
        publisher_instance = get_publisher(request.user)

        # get all the publisher books
        books = Book.objects.filter(publisher=publisher_instance)

        ## FiLters
        if request.query_params.get('author'):
            author = request.query_params.get('author')
            books = books.filter(author=author)
        
        categories = request.query_params.getlist('categories', None) 
        if categories:
            category_filters = Q()
            for category in categories:
                category_filters |= Q(categories__icontains=json.dumps(category))

            books = books.filter(category_filters)

        book_format = request.query_params.get('book_format', None)
        if book_format:
            books = books.filter(format=book_format)

        if not request.query_params.get('start_date'):
            return Response({"message":"you must specify start and end date"}, 400)

        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')

        all_publisher_bookshelf_additions = []
        return_data_list = []

        for book in books:

            shelf_additions = book.shelf_additions
            start_date_obj =  datetime.strptime(start_date, "%Y-%m-%d").date()
            end_date_obj =  datetime.strptime(end_date, "%Y-%m-%d").date()
            for addition in shelf_additions:
                addition_date = datetime.strptime(addition['date'], "%Y-%m-%d").date()
                if start_date_obj <= addition_date <= end_date_obj:
                    all_publisher_bookshelf_additions.append(addition)

        
        all_dates = set([addition['date'] for addition in all_publisher_bookshelf_additions ])

        for date in all_dates:
            books_added_in_date = []
            for addition in all_publisher_bookshelf_additions:
                if addition['date'] == date:
                    books_added_in_date.append(addition)

            data_dict = {}
            data_dict['date'] = date
            data_dict['books'] = books_added_in_date

            return_data_list.append(data_dict)

        return Response({
            "message":"successfull",
            "data": return_data_list
        }, 200)



class PublisherGetTotalBookReadsAndEarningsView(generics.RetrieveAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # get the publisher
        publisher_instance = get_publisher(request.user)

        # get all the publisher books
        books = Book.objects.filter(publisher=publisher_instance)
         ## FiLters
        if request.query_params.get('author'):
            author = request.query_params.get('author')
            books = books.filter(author=author)
        
        categories = request.query_params.getlist('categories', None) 
        if categories:
            category_filters = Q()
            for category in categories:
                category_filters |= Q(categories__icontains=json.dumps(category))

            books = books.filter(category_filters)

        book_format = request.query_params.get('book_format', None)
        if book_format:
            books = books.filter(format=book_format)

        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')

        date_strings = get_date_strings(start_date, end_date)

        
        # dates = [str(datetime.now().strptime()), "24-05-2023", "23-05-2023", "25-05-2023"]
        books_list = []
        date_dict_list = []

        for date in date_strings:
            books_in_date = []
            for book in books:
                book_data = {
                    "book_id": str(book.id),
                    "book_name": book.name,
                    "total_reads": random.randint(100, 10000),
                    "total_earnings": random.randint(100, 10000),
                    "book_cover": book.book_cover.url if book.book_cover else None,
                    "categories": book.categories
                }
                books_in_date.append(book_data)

            data_dict = {
                    "date": date,
                    "books": books_in_date
                }
            date_dict_list.append(data_dict)

        return Response({
            "message":"successfull",
            "data": date_dict_list
        }, 200)
            


class PublisherTopCategoriesView(generics.RetrieveAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # get the publisher
        publisher_instance = get_publisher(request.user)

        # get all the publisher books
        books = Book.objects.filter(publisher=publisher_instance)

        categories = []
        formats = []
        subjects = []

        for book in books:
            book_cat = book.categories
            book_cat = list(set(book_cat))
            for cat in book_cat:
                categories.append(cat)
            
            formats.append(book.format)

            for subject in book.subject.all():
                subjects.append(subject) # if not subject in subjects else None

        
        categories = list(set(categories))
        formats = list(set(formats))
        subjects = list(set(subjects))
        print(f"######### no of subjects:{len(subjects)}########")

        formats_data = []
        subjects_data = []
        categories_data = []

        for format in formats:
            books_with_format = books.filter(format=format).count()
            data = {
                "format": format,
                "books_with_format": books_with_format
            }
            formats_data.append(data)

        for subject in subjects:
            books_with_subject = books.filter(subject=subject).count()
            data = {
                "subject": subject.name,
                "books_with_subject": books_with_subject
            }
            subjects_data.append(data)


        for cat in categories:
            books_with_category = len([book for book in books if cat in book.categories])
            data = {
                "category":cat,
                "books_with_category": books_with_category
            }
            categories_data.append(data)


        return_data = {}
        return_data['categories'] = categories_data
        return_data['formats'] = formats_data,
        return_data['subjects'] = subjects_data

        return Response({
            "message":"successfull",
            "data": return_data
        })
    

class PublisherBookPropertiesView(generics.RetrieveAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request):
        # get the publisher
        publisher_instance = get_publisher(request.user)

        if request.query_params.get("property", None) in ["authors", "categories", "formats"] == False:
            return Response({
                "message": f"you must submit a property param that is either authors, categories or formats "
            }, 400)

        # get all the publisher books
        books = Book.objects.filter(publisher=publisher_instance)

        if request.query_params.get("property") == "authors":

            all_authors = [book.author for book in books]

            all_authors = list(set(all_authors))

            total_pages = self.paginator.total_pages(len(all_authors))
            data = self.paginate_queryset(all_authors)

        elif request.query_params.get("property") == "categories":
            all_categories = []
            for book in books:
                book_categories = book.categories
                for _cat in book_categories:
                    all_categories.append(_cat)
            
            all_categories = list(set(all_categories))

            total_pages = self.paginator.total_pages(len(all_categories))
            data = self.paginate_queryset(all_categories)

        
        elif request.query_params.get("property") == "formats":
            all_formats = [book.format for book in books]
            all_formats = list(set(all_formats))

            total_pages = self.paginator.total_pages(len(all_formats))
            data = self.paginate_queryset(all_formats)

        return Response({
            "message":"successfull",
            "total_pages": total_pages,
            "data": data
        })


class PublisherGetBookKeyWordsView(generics.RetrieveAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request, book):

        publisher_instance = get_publisher(request.user)

        book_instance = get_object_or_404(Book, id=book)

        if book_instance.publisher != publisher_instance:
            return Response({"message":"you are not a publisher of this book"}, 400)
        
        return Response({"keywords":book_instance.keywords}, 200)
    

class PublisherKeywordsView(generics.RetrieveAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request, publisher_id):

        publisher_instance = get_object_or_404(Publisher, id=publisher_id)
        
        return Response({"keywords":publisher_instance.keywords}, 200)
        

class AdminBookListView(generics.ListAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def list(self, request):

        books = Book.objects.all()
        if request.query_params.get("name", None):
            name_param = request.query_params['name']
            books = books.filter(name__icontains=name_param)

        status_param = request.query_params.get("status", None)
        if status_param:
            books = books.filter(status=status_param)

        response_data = {}
        response_data["message"] = "successfull"

    
        books = self.paginate_queryset(books)


        books_data = []

        for book in books:
            all_ratings = [review.rating for review in BookReview.objects.filter(book=book)]
            average_rating = mean(all_ratings) if len(all_ratings) > 0 else None

            _book = {
              "illustrator":book.illustrator,
              "publication_date": book.publication_date,
              "id": str(book.id),
              "level": book.level,
              "publisher": str(book.publisher.id),
              "subjects":book.subjects,
              "author": book.author,
              "categories":book.categories,
              "book_cover":book.book_cover.url if book.book_cover else None,
              "name": book.name,
              "status": book.status,
              "average_rating": average_rating,
              "description": book.short_description,
              "date_created": str(book.date_created),
              "publisher_name": book.publisher.name,
            }

            books_data.append(_book)
        
        return self.get_paginated_response(books_data)
