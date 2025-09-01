import io
import json
from django.shortcuts import get_object_or_404, render
from rest_framework.permissions import IsAuthenticated
from app.authentication import TimedAuthTokenAuthentication
from rest_framework import generics, status
from app.utils.publisher_util_functions import get_publisher
from app.utils.util_functions import is_allowed_access_to_item, is_part_of_paid_plan_catalogues, is_school_allowed_access_to_item
from contentApp.models import *
from contentApp.serializers import *
from rest_framework.response import Response
from django.db.models import Q
from contentApp.utils.content_app_utils import is_verified_school_member, process_assignments_from_spreadsheet
from django.http import FileResponse
from io import TextIOWrapper
import csv
import ast

class ThumbnailUploadView(generics.CreateAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):

        publisher = get_publisher(request.user)

        if not publisher:
            return Response({
                "message":"you need a publisher account"
            },400)
        
        serializer = ThumbnailSerializer(data=request.data)

        serializer.is_valid(raise_exception=True)

        thumbnail = serializer.save()

        return Response({
            "message":"Thumbnail uploaded successfully",
            "id": str(thumbnail.id),
        }, 200)



class ContentUploadView(generics.CreateAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request, *args, **kwargs):

        publisher = get_publisher(request.user)

        if not publisher:
            return Response({
                "message":"you need a publisher account"
            },400)

        serializer = ContentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        content = serializer.save()
        content.owner = publisher
        content.save()

        # add the content keywords to the publisher keywords
        content_keywords:list = serializer.validated_data["keywords"]
        publisher_keywords:list = publisher.keywords

        for _kw in content_keywords:
            if _kw not in publisher_keywords:
                publisher_keywords.append(_kw)
        publisher.keywords = publisher_keywords
        publisher.save()

        return Response({
            'id': str(content.id),
            "message":"content uploaded successfully"
        }, 200)
    

class ContentListView(generics.ListAPIView):

    def list(self, request, *args, **kwargs):
        
        contents = Content.objects.filter(status="PUBLISHED")
        # contents = Content.objects.all()

        # content_id param
        content = request.query_params.get("content_id", None)
        if content:
            contents = contents.filter(id=content)

        # APPLY FILTERS
        content_type = request.query_params.get("content_type", None)
        if content_type:
            contents = contents.filter(content_type=content_type)
        
        title = request.query_params.get("title", None)
        if title:
            contents = contents.filter(Q(title__icontains=title) | Q(keywords__icontains=title))
            
        categories = request.query_params.getlist('categories', None)
        if categories:
            category_filters = Q()
            for category in categories:
                category_filters |= Q(categories__icontains=json.dumps(category))

            contents = contents.filter(category_filters)

        grade_levels = request.query_params.getlist('grade_levels', None)
        if grade_levels:
            grade_level_filters = Q()
            for gl in grade_levels:
                grade_level_filters |= Q(grade_levels__icontains=json.dumps(gl))

            contents = contents.filter(grade_level_filters)

        if request.query_params.get('curriculum'):
            contents = contents.filter(curriculum__name__icontains=request.query_params.get('curriculum'))
        
        if request.query_params.get('subject'):
            contents = contents.filter(subject__name__icontains=request.query_params.get('subject'))

        if request.query_params.get('publisher'):
            contents = contents.filter(owner=request.query_params.get('owner'))
            
        # filter for skill
        if request.query_params.get("skills"):
            skills = request.query_params.get("skills")
            
            contents = contents.filter(
                skills__contains=[{"id":request.query_params.get("skills")}]
            )
    
        # filter for unit
        if request.query_params.get("units"):
            units = request.query_params.get("units")
            
            contents = contents.filter(
                skills__contains=[{"unit":{"id":request.query_params.get("units")}}]
            )
            
        # filter for subject
        if request.query_params.get("subjects"):
            subjects = request.query_params.get("subjects")
            
            contents = contents.filter(
                skills__contains=[{"subject":{"id":request.query_params.get("subjects")}}]
            )
            
        # filter for grades
        if request.query_params.get("grades"):
            grades = request.query_params.get("grades")
            
            contents = contents.filter(
                skills__contains=[{"grade":{"id":request.query_params.get("grades")}}]
            )
            
        # filter for standards
        if request.query_params.get("standards"):
            standards = request.query_params.get("standards")
            
            contents = contents.filter(
                skills__contains=[{"standard":{"id":request.query_params.get("standards")}}]
            )
        
            
        # filter for 


        # Sorting
        sorting = request.query_params.get('sort', None)
        if sorting == 'most_recent':
            contents = contents.order_by('-date_created')

        elif sorting == 'title_asc':
            contents = contents.order_by('title')  # Sort by title in ascending order

        elif sorting == 'title_desc':
            contents = contents.order_by('-title')  # Sort by title in descending order

        elif sorting == 'popularity':
            contents = contents.order_by('-view_count') # sort by number of views

        elif sorting == 'relevance':
            contents = contents.order_by('content_type') # sort by relevance to be properly implemented later.
        
        else:
            pass

        total_count = len(contents)
        
        # Pagination
        page_size = self.request.query_params.get('page_size', None)
        if page_size:
            try:
                page_size = int(page_size)
                self.paginator.page_size = page_size
            except ValueError:
                pass  # Invalid page_size parameter, ignore it and use default

        contents = self.paginate_queryset(contents)
        if contents is None:
            return self.get_paginated_response([])  # Handle the edge case of no results or invalid page requested

        # Getting total pages from the paginator
        total_pages = self.paginator.page.paginator.num_pages
        
        serializer = ContentListOutSerializer(contents, many=True)


        return Response({
            "message":"successfull",
            "total_pages": total_pages,
            "data": serializer.data,
            "total_count": total_count
        }, 200)


class ContentUpdateView(generics.UpdateAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    queryset = Content.objects.all()
    serializer_class = ContentUpdateSerializer
    
    def update(self, request, *args, **kwargs):
        content = self.get_object()
        publisher_instance = get_publisher(request.user)

        if  not content.owner == None or content.owner == publisher_instance:
            partial = kwargs.pop('partial', False)
            instance = self.get_object()
            serializer = self.get_serializer(instance, data=request.data, partial=partial)
            serializer.is_valid(raise_exception=True)
            self.perform_update(serializer)

            if getattr(instance, '_prefetched_objects_cache', None):
                # If 'prefetch_related' has been applied to a queryset, we need to
                # forcibly invalidate the prefetch cache on the instance.
                instance._prefetched_objects_cache = {}

            return Response(ContentUpdateResponseSerializer(instance).data, status=status.HTTP_200_OK)
        else:
            return Response({
                "message":"you do not have permission to perform this action"
            },400)
   
   
# class AddSkillToContent(generics.UpdateAPIView):
#     authentication_classes = [TimedAuthTokenAuthentication]
#     permission_classes = [IsAuthenticated]

#     queryset = Content.objects.all()
#     serializer_class = AddSkillsToContentSerializer
    
#     def update(self, request, *args, **kwargs):
#         content = self.get_object()
#         serializer = self.get_serializer(content, data=request.data)
#         serializer.is_valid(raise_exception=True)
#         result = serializer.save(**{"instance":content})
#         return Response(ContentSerializer(result).data)


class AdminContentUpdateView(generics.UpdateAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    queryset = Content.objects.all()
    serializer_class = ContentSerializer
    
    def update(self, request, *args, **kwargs):
        content = self.get_object()

        return super().update(request, *args, **kwargs)
    

class AdminViewContentView(generics.RetrieveAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    queryset = Content.objects.all()
    serializer_class = ContentOutSerializer
    
    def get(self, request, *args, **kwargs):
        content = self.get_object()

        return super().get(request, *args, **kwargs)


class ContentDeleteView(generics.DestroyAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    queryset = Content.objects.all()
    serializer_class = ContentSerializer
    
    def destroy(self, request, *args, **kwargs):
        content = self.get_object()
        publisher_instance = get_publisher(request.user)

        if  content.owner == None or content.owner == publisher_instance:
            return super().destroy(request, *args, **kwargs)
        else:
            return Response({
                "message":"you do not have permission to perform this action"
            },400)


class GetCategoriesView(generics.ListAPIView):

    def list(self, request, *args, **kwargs):
        
        return Response({
            'message':'successfull',
            'data': CATEGORIES
        })
    

class GetGradeLevelsView(generics.ListAPIView):
    
    def list(self, request, *args, **kwargs):
        
        return Response({
            'message':'successfull',
            'data': GRADE_LEVELS
        })


class ContentFetchView(generics.RetrieveAPIView):
    queryset = Content.objects.all()
    serializer_class = ContentUpdateResponseSerializer
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        content_instance = self.get_object()
        user_profile_instance = UserProfile.objects.filter(user=request.user)
        if user_profile_instance.exists() == False:
            return Response({'message':'user profile not found'}, 400)
        user_profile_instance = user_profile_instance.first()

        # check if the user is allowed to access the book
        if is_allowed_access_to_item(content_instance, user_profile_instance) == False:
            return Response(status=403)

        serializer = self.get_serializer(content_instance)
        return Response(serializer.data)
    
class DownLoadContentFromSlate(generics.RetrieveAPIView):
    def get(self, request, content, school):

        slate_token = request.query_params.get('slate_token')
        if not slate_token:
            return Response({"message":"you must send a slate token"})
        
        if is_verified_school_member(slate_token=slate_token, school=school) == False:
            return Response({'message':'could not verify your membership of school'}, 400)
        
       
        content_instance = Content.objects.filter(id=content).first()

         # get the school
        school_instance = School.objects.filter(slate_id=school)
        if school_instance.exists() == False and is_part_of_paid_plan_catalogues(content_instance):
            return Response({'message':'It appears your school does not have an active subscription on the content app. Please contact your administrator'}, 400)



        if school_instance.exists():
            school_instance = school_instance.first()
            if is_school_allowed_access_to_item(item=content_instance, school_instance=school_instance) == False:
                return Response({'message':'you do not have access to the item. Please contact your administrator'}, 400)
        
        # get the file object and return it
        content_file = content_instance.content_file
        if content_file:
            # Open the file and return it as a response
            try:
                file_path = content_file.path
                with open(file_path, 'rb') as file:
                    response = FileResponse(io.BytesIO(file.read()))
                    response['Content-Disposition'] = f'attachment; filename="{content_file.name}"'
                    # increase view count
                    content_instance.view_count += content_instance.view_count
                    content_instance.save()
                    return response
            except IOError:
                return Response({'message': 'Error reading the file'}, 500)
        else:
            return Response({'message': 'The content file does not exist'}, 404)


        

        
    

class ContentFetchFromSchool(generics.RetrieveAPIView):
    queryset = Content.objects.all()
    serializer_class = ContentSerializer
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self,request,school, content):
        pass



class UploadQuizesFromSpreadSheet(generics.CreateAPIView):
    def post(self, request, *args, **kwargs):
        sheet = request.FILES.get("spread_sheet")

        data = process_assignments_from_spreadsheet(sheet)

        return Response({
            'message':'successfull',
            'data':data
        })


class GetContentKeyWordsView(generics.RetrieveAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request, content):

        publisher_instance = get_publisher(request.user)

        content_instance = get_object_or_404(Content, id=content)

        if content_instance.owner != publisher_instance:
            return Response({"message":"you are not a publisher of this book"}, 400)

        return Response({"keywords":content_instance.keywords})
    

class SchoolBuyContentView(generics.CreateAPIView):
    def post(self, request, *args, **kwargs):
        
        serializer = SchoolBuyContentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        school_id = serializer.validated_data['school']
        content_id = serializer.validated_data['content']
        content_id = str(content_id)

        school_instance = School.objects.filter(id = school_id)
        if school_instance.exists() == False:
            return Response({"message":"could not find school with id"}, 400)
        
        school_instance = school_instance.first()

        school_brought_contents:list = school_instance.brought_contents

        if content_id in school_brought_contents:
            return Response({"message":"school already owns content"}, 400)
        
        school_brought_contents.append(content_id)

        school_instance.brought_contents = school_brought_contents
        school_instance.save()

        return Response({"message":"content successfullly brought"}, 200)


class PublisherGetContentsView(generics.ListAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):
        
        publisher_instance = get_publisher(user=request.user)

        if publisher_instance == None:
            return Response({"message":"You do not have a publisher account"}, 400)

        contents = Content.objects.filter(owner=publisher_instance)

        content = request.query_params.get("content_id", None)
        if content:
            contents = contents.filter(id=content)

        # APPLY FILTERS
        content_types = request.query_params.getlist("content_type")
        if content_types:
            contents = contents.filter(content_type__in=content_types)
        
        title = request.query_params.get("title", None)
        if title:
            contents = contents.filter(Q(title__icontains=title) | Q(keywords__icontains=title))

        categories = request.query_params.getlist('categories', None)
        if categories:
            category_filters = Q()
            for category in categories:
                category_filters |= Q(categories__icontains=json.dumps(category))

            contents = contents.filter(category_filters)

        grade_levels = request.query_params.getlist('grade_levels', None)
        if grade_levels:
            grade_level_filters = Q()
            for gl in grade_levels:
                grade_level_filters |= Q(grade_levels__icontains=json.dumps(gl))

            contents = contents.filter(grade_level_filters)

        if request.query_params.get('curriculum'):
            contents = contents.filter(curriculum__name__icontains=request.query_params.get('curriculum'))
        
        if request.query_params.get('subject'):
            contents = contents.filter(subject__name__icontains=request.query_params.get('subject'))


        # Sorting
        sorting = request.query_params.get('sort', None)
        if sorting == 'most_recent':
            contents = contents.order_by('-date_created')

        elif sorting == 'title_asc':
            contents = contents.order_by('title')  # Sort by title in ascending order

        elif sorting == 'title_desc':
            contents = contents.order_by('-title')  # Sort by title in descending order

        elif sorting == 'popularity':
            contents = contents.order_by('-view_count') # sort by number of views

        elif sorting == 'relevance':
            contents = contents.order_by('content_type') # sort by relevance to be properly implemented later.
        
        else:
            pass
        
        _contents = self.paginate_queryset(contents)
        data = ContentListOutSerializer(_contents, many=True).data
        return self.get_paginated_response(data)

class PublisherGetContentSnippet(generics.RetrieveAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request, content_id):
        publisher_instance = get_publisher(user=request.user)

        if publisher_instance == None:
            return Response({"message":"You do not have a publisher account"}, 400)

        content_instance = Content.objects.filter(id=content_id).first()

        if content_instance == None:
            return Response({"message":"could not find content with id"}, 400)

        if content_instance.owner != publisher_instance:
            return Response({"message":"you are not a publisher of this book"}, 400)

        return Response({"content_snippet":content_instance.content_snippet_file.url if content_instance.content_snippet_file else None}, 200)
    

class PublisherGetContentFile(generics.RetrieveAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request, content_id):
        publisher_instance = get_publisher(user=request.user)

        if publisher_instance == None:
            return Response({"message":"You do not have a publisher account"}, 400)

        content_instance = Content.objects.filter(id=content_id).first()

        if content_instance == None:
            return Response({"message":"could not find content with id"}, 400)

        if content_instance.owner != publisher_instance:
            return Response({"message":"you are not a publisher of this book"}, 400)

        return Response({"content_file":content_instance.content_file.url if content_instance.content_file else None, "quiz_config": content_instance.quiz_config, "content_url":content_instance.content_url}, 200)




class CSVQUploadView(generics.CreateAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def create(self, request, *args, **kwargs):
        publisher_instance = get_publisher(user=request.user)
        # Check if file is provided
        csv_file = request.FILES.get('file')
        if not csv_file:
            return Response({"detail": "No file was provided."}, status=400)
        
        csv_file = TextIOWrapper(csv_file.file, encoding='utf-8')
        reader = csv.DictReader(csv_file)

        for row in reader:
            # Extract and parse data from CSV
            title = row.get('name').strip('"')
            description = row.get('description').strip('"')
            
            # Parse grade_levels from string to actual list
            grade_levels_str = row.get('grade_levels').strip('"')
            grade_levels = ast.literal_eval(grade_levels_str)
            
            # Parse subjects from string to list
            subjects_str = row.get('subjects').strip('"')
            subjects = ast.literal_eval(subjects_str)
            subject_instances = []
            for subj in subjects:
                subject_instance, created = Subject.objects.get_or_create(name=subj)
                subject_instances.append(subject_instance)

            # Process curriculum
            curriculum_instance, _ = Curriculum.objects.get_or_create(name="Nigerian")

            # Parse quiz_config from string to dictionary
            quiz_config_str = row.get('quiz_config').strip('"')
            quiz_config = ast.literal_eval(quiz_config_str)

            # Create Content instance
            content = Content(
                content_type='quiz',
                title=title,
                description=description,
                grade_levels=grade_levels,
                languages=['english'],
                quiz_config=quiz_config,
                owner=publisher_instance
            )
            content.save()
            content.subject.set(subject_instances)
            content.curriculum.add(curriculum_instance)

        return Response({"detail": "CSV processed successfully."}, status=201)



class SimilarContentsView(generics.ListAPIView):
    
    def list(self, request, *args, **kwargs):
        content_id = kwargs.get('content_id')
        try:
            main_content = Content.objects.get(id=content_id)
        except Content.DoesNotExist:
            return Response({"message": "Content not found."}, status=400)

        similar_contents = Content.objects.exclude(id=content_id)
        similar_contents = similar_contents.filter(
            Q(subject__in=main_content.subject.all()) |
            Q(grade_levels__contains=main_content.grade_levels) |
            Q(keywords__overlap=main_content.keywords)
        )

        # Sorting (default to most_recent if not specified)
        sorting = request.query_params.get('sort', 'most_recent')
        if sorting == 'most_recent':
            similar_contents = similar_contents.order_by('-date_created')
        elif sorting == 'title_asc':
            similar_contents = similar_contents.order_by('title')
        elif sorting == 'title_desc':
            similar_contents = similar_contents.order_by('-title')
        elif sorting == 'popularity':
            similar_contents = similar_contents.order_by('-view_count')
        elif sorting == 'relevance':
            similar_contents = similar_contents.order_by('content_type')
        else:
            pass

        total_count = len(similar_contents)

        # Pagination
        page_size = self.request.query_params.get('page_size', None)
        if page_size:
            try:
                page_size = int(page_size)
                self.paginator.page_size = page_size
            except ValueError:
                pass  # Invalid page_size parameter, ignore it and use default

        similar_contents = self.paginate_queryset(similar_contents)
        if similar_contents is None:
            return self.get_paginated_response([])  # Handle the edge case of no results or invalid page requested

        # Getting total pages from the paginator
        total_pages = self.paginator.page.paginator.num_pages

        serializer = ContentOutSerializer(similar_contents, many=True)
        
        return Response({
            "message": "successfull",
            "total_pages": total_pages,
            "data": serializer.data,
            "total_count": total_count
        }, status=200)



class ContentApprovalView(generics.UpdateAPIView):
    queryset = Content.objects.all()
    serializer_class = ContentSerializer
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def update(self, request, *args, **kwargs):
        content_instance = self.get_object()
        content_instance.status = "PUBLISHED"
        content_instance.save()
        
        # We return the updated object so that the frontend can immediately reflect the changes
        serializer = self.get_serializer(content_instance)
        return Response(serializer.data, status=status.HTTP_200_OK)
    

class AdminContentRejectView(generics.CreateAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def post(self, request, content_id):
        content_instance = Content.objects.filter(id=content_id).first()
        if content_instance == None:
            return Response({"message":"could not find content with id"}, 400)
        
        content_instance.status = "REJECTED"
        content_instance.save()

        return Response({"message":"content rejected"}, 200)


class ContentUnpublishView(generics.UpdateAPIView):
    queryset = Content.objects.all()
    serializer_class = ContentSerializer
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def update(self, request, *args, **kwargs):
        content_instance = self.get_object()
        content_instance.status = "DRAFT"
        content_instance.save()
        
        # We return the updated object so that the frontend can immediately reflect the changes
        serializer = self.get_serializer(content_instance)
        return Response(serializer.data, status=status.HTTP_200_OK)
    


class AdminContentsView(generics.ListAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):
        

        contents = Content.objects.all()

        content = request.query_params.get("content_id", None)
        if content:
            contents = contents.filter(id=content)

        # APPLY FILTERS
        content_types = request.query_params.getlist("content_type")
        if content_types:
            contents = contents.filter(content_type__in=content_types)

        status = request.query_params.get("status", None)
        if status:
            # convert the status to uppercase
            status = status.upper()
            contents = contents.filter(status=status)
        
        title = request.query_params.get("title", None)
        if title:
            contents = contents.filter(Q(title__icontains=title) | Q(keywords__icontains=title))

        categories = request.query_params.getlist('categories', None)
        if categories:
            category_filters = Q()
            for category in categories:
                category_filters |= Q(categories__icontains=json.dumps(category))

            contents = contents.filter(category_filters)

        publisher_name = request.query_params.get('publisher_name', None)
        if publisher_name:
            contents = contents.filter(owner__name__icontains=publisher_name)

        grade_levels = request.query_params.getlist('grade_levels', None)
        if grade_levels:
            grade_level_filters = Q()
            for gl in grade_levels:
                grade_level_filters |= Q(grade_levels__icontains=json.dumps(gl))

            contents = contents.filter(grade_level_filters)

        if request.query_params.get('curriculum'):
            contents = contents.filter(curriculum__name__icontains=request.query_params.get('curriculum'))
        
        if request.query_params.get('subject'):
            contents = contents.filter(subject__name__icontains=request.query_params.get('subject'))


        # Sorting
        sorting = request.query_params.get('sort', None)
        if sorting == 'most_recent':
            contents = contents.order_by('-date_created')

        elif sorting == 'title_asc':
            contents = contents.order_by('title')  # Sort by title in ascending order

        elif sorting == 'title_desc':
            contents = contents.order_by('-title')  # Sort by title in descending order

        elif sorting == 'popularity':
            contents = contents.order_by('-view_count') # sort by number of views

        elif sorting == 'relevance':
            contents = contents.order_by('content_type') # sort by relevance to be properly implemented later.
        
        else:
            pass
        
        _contents = self.paginate_queryset(contents)
        data = ContentListOutSerializer(_contents, many=True).data
        return self.get_paginated_response(data)
    

class GetPublisherFollowStatusView(generics.RetrieveAPIView):
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]

    def get(self, request, publisher_id):
        publisher_instance = Publisher.objects.filter(id=publisher_id)
        if publisher_instance.exists() == False:
            return Response({'message':'publisher not found'}, 400)
        publisher_instance = publisher_instance.first()
        user_profile_instance = UserProfile.objects.filter(user=request.user)
        if user_profile_instance.exists() == False:
            return Response({'message':'user profile not found'}, 400)
        user_profile_instance = user_profile_instance.first()

        if user_profile_instance in publisher_instance.followers.all():
            return Response({"follow_status":True}, 200)
        else:
            return Response({"follow_status":False}, 200)
