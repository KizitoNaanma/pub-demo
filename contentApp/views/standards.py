from typing import Any, Optional

from django.db.models import Q
from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema
from rest_framework import generics, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import Request

from app.authentication import TimedAuthTokenAuthentication
from contentApp import filters, models, serializers
from contentApp.models import standards as standardModels


class CommonViewSet(viewsets.ModelViewSet):
    serializer_class = serializers.ResponseSerializer
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend]


class StandardViewset(CommonViewSet):
    queryset = models.Standard.objects.all().order_by("sequence__number")
    filterset_class = filters.StandardFilter
    http_method_names = ["post", "get"]

    def get_serializer_class(self):
        if self.action == "create":
            return serializers.StandardRequestSerializer
        return super().get_serializer_class()

    def create(self, request: Request, *args: Any, **kwargs: Any):
        serializer = self.get_serializer(data=request.data)
        _ = serializer.is_valid(raise_exception=True)
        result = serializer.save(**{"user": self.request.user})
        return Response(self.get_serializer_class()(result).data)

    @extend_schema(responses=serializers.StandardMinimalResponseSerializer(many=True))
    @action(detail=False, methods=["GET"])
    def minimal(self, request: Request):
        standards = self.get_queryset()
        return Response(
            serializers.StandardMinimalResponseSerializer(standards, many=True).data
        )

    @extend_schema(responses=serializers.GradeMinimalResponseSerializer(many=True))
    @action(detail=True, methods=["GET"])
    def grades(self, request: Request, pk: Optional[str] = None):
        grades = models.Grade.objects.filter(standard__id=pk).order_by(
            "sequence__number"
        )
        return Response(
            serializers.GradeMinimalResponseSerializer(grades, many=True).data
        )


class GradeViewset(CommonViewSet):
    queryset = models.Grade.objects.all().order_by("sequence__number")
    filterset_class = filters.GradeFilter
    http_method_names = ["post", "get"]

    def get_serializer_class(self):
        if self.action == "create":
            return serializers.GradeRequestSerializer
        return super().get_serializer_class()

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        _ = serializer.is_valid(raise_exception=True)
        result = serializer.save(**{"user": self.request.user})
        return Response(self.get_serializer_class()(result).data)

    @extend_schema(responses=serializers.GradeMinimalResponseSerializer(many=True))
    @action(detail=False, methods=["GET"])
    def minimal(self, request: Request):
        grades = self.get_queryset()
        return Response(
            serializers.GradeMinimalResponseSerializer(grades, many=True).data
        )

    @extend_schema(responses=serializers.SubjectMinimalResponseSerializer(many=True))
    @action(detail=True, methods=["GET"])
    def subjects(self, request: Request, pk: Optional[str] = None):
        subjects = standardModels.Subject.objects.filter(grade__id=pk).order_by(
            "sequence__number"
        )
        return Response(
            serializers.SubjectMinimalResponseSerializer(subjects, many=True).data
        )


class SubjectViewset(CommonViewSet):
    queryset = standardModels.Subject.objects.all().order_by("sequence__number")
    filterset_class = filters.SubjectFilter
    http_method_names = ["post", "get"]

    def get_queryset(self):
        queryset = super().get_queryset()
        return self.filter_queryset(queryset)

    def get_serializer_class(self):
        if self.action == "create":
            return serializers.SubjectRequestSerializer
        return super().get_serializer_class()

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        _ = serializer.is_valid(raise_exception=True)
        result = serializer.save(**{"user": self.request.user})
        return Response(self.get_serializer_class()(result).data)

    @extend_schema(responses=serializers.SubjectMinimalResponseSerializer(many=True))
    @action(detail=False, methods=["GET"])
    def minimal(self, request: Request):
        subjects = self.get_queryset()
        return Response(
            serializers.SubjectMinimalResponseSerializer(subjects, many=True).data
        )

    @extend_schema(responses=serializers.UnitMinimalResponseSerializer(many=True))
    @action(detail=True, methods=["GET"])
    def units(self, request: Request, pk: Optional[str] = None):
        units = standardModels.Unit.objects.filter(subject__id=pk).order_by(
            "sequence__number"
        )
        return Response(
            serializers.UnitMinimalResponseSerializer(units, many=True).data
        )

    @extend_schema(responses=serializers.SkillMinimalResponseSerializer(many=True))
    @action(detail=True, methods=["GET"])
    def skills(self, request: Request, pk: Optional[str] = None):
        queryset = standardModels.Skill.objects.filter(subject__id=pk).order_by(
            "-unit__sequence__sequence__number", "-sequence__number"
        )
        search = request.query_params.get("search")
        if search:
            queryset = queryset.filter(
                Q(code__icontains=search) | Q(objectives__icontains=search)
            )

        skills = self.paginate_queryset(queryset)
        data = serializers.SkillMinimalResponseSerializer(skills, many=True).data
        return self.get_paginated_response(data)

    @extend_schema(responses=serializers.ThemeMinimalResponseSerializer(many=True))
    @action(detail=True, methods=["GET"])
    def themes(self, request: Request, pk: Optional[str] = None):
        themes = standardModels.Theme.objects.filter(subject__id=pk).order_by(
            "sequence__number"
        )
        return Response(
            serializers.ThemeMinimalResponseSerializer(themes, many=True).data
        )


class ThemeViewset(CommonViewSet):
    queryset = standardModels.Theme.objects.all().order_by("sequence__number")
    filterset_class = filters.ThemeFilter
    http_method_names = ["post", "get"]

    def get_serializer_class(self):
        if self.action == "create":
            return serializers.ThemeRequestSerializer
        return super().get_serializer_class()

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        _ = serializer.is_valid(raise_exception=True)
        result = serializer.save(**{"user": self.request.user})
        return Response(self.get_serializer_class()(result).data)

    @extend_schema(responses=serializers.ThemeMinimalResponseSerializer(many=True))
    @action(detail=False, methods=["GET"])
    def minimal(self, request: Request):
        themes = self.get_queryset()
        return Response(
            serializers.ThemeMinimalResponseSerializer(themes, many=True).data
        )

    @extend_schema(responses=serializers.UnitMinimalResponseSerializer(many=True))
    @action(detail=True, methods=["GET"])
    def units(self, request: Request, pk: Optional[str] = None):
        units = standardModels.Unit.objects.filter(theme__id=pk).order_by(
            "sequence__number"
        )
        return Response(
            serializers.UnitMinimalResponseSerializer(units, many=True).data
        )

    @extend_schema(responses=serializers.SkillMinimalResponseSerializer(many=True))
    @action(detail=True, methods=["GET"])
    def skills(self, request: Request, pk: Optional[str] = None):
        queryset = standardModels.Skill.objects.filter(theme__id=pk).order_by(
            "-unit__sequence__sequence__number", "-sequence__number"
        )
        search = request.query_params.get("search")
        if search:
            queryset = queryset.filter(
                Q(code__icontains=search) | Q(objectives__icontains=search)
            )

        skills = self.paginate_queryset(queryset)
        data = serializers.SkillMinimalResponseSerializer(skills, many=True).data
        return self.get_paginated_response(data)


class UnitViewset(CommonViewSet):
    queryset = models.Unit.objects.all()
    filterset_class = filters.UnitFilter
    http_method_names = ["post", "get"]

    def get_serializer_class(self):
        if self.action == "create":
            return serializers.UnitRequestSerializer
        return super().get_serializer_class()

    def create(self, request: Request, *args: Any, **kwargs: Any):
        serializer = self.get_serializer(data=request.data)
        _ = serializer.is_valid(raise_exception=True)
        result = serializer.save(**{"user": self.request.user})
        return Response(self.get_serializer_class()(result).data)

    @extend_schema(responses=serializers.UnitMinimalResponseSerializer(many=True))
    @action(detail=False, methods=["GET"])
    def minimal(self, request: Request):
        units = self.get_queryset()
        return Response(
            serializers.UnitMinimalResponseSerializer(units, many=True).data
        )


    @extend_schema(responses=serializers.SkillMinimalResponseSerializer(many=True))
    @action(detail=True, methods=["GET"])
    def skills(self, request: Request, pk: Optional[str] = None):
        queryset = standardModels.Skill.objects.filter(unit__id=pk).order_by(
            "-unit__sequence__sequence__number", "-sequence__number"
        )
        search = request.query_params.get("search")
        if search:
            queryset = queryset.filter(
                Q(code__icontains=search) | Q(objectives__icontains=search)
            )

        skills = self.paginate_queryset(queryset)
        data = serializers.SkillMinimalResponseSerializer(skills, many=True).data
        return self.get_paginated_response(data)


class SkillViewset(CommonViewSet):
    queryset = models.Skill.objects.all()
    filterset_class = filters.SkillFilter

    def get_serializer_class(self):
        if self.action == "create":
            return serializers.SkillRequestSerializer
        return super().get_serializer_class()

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        _ = serializer.is_valid(raise_exception=True)
        result = serializer.save(**{"user": self.request.user})
        return Response(self.serializer_class(result).data)


class BulkUploadViewset(generics.CreateAPIView):
    serializer_class = serializers.BulkSkillSerializer
    authentication_classes = [TimedAuthTokenAuthentication]
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid()
        value = serializer.save()
        return Response(value)


class GradeSummary(generics.ListAPIView):
    filter_backends = [DjangoFilterBackend]
    # filterset_class = filters.GradeSummaryFilter

    def new_list(self, request, *args, **kwargs):
        filter
        skills_qs = models.Skill.objects.filter(grade__id__in=[]).order_by(
            "sequence__number", "grade__sequence__number"
        )

        for skill in skills_qs:
            pass

    def list(self, request, *args, **kwargs):
        # View to get the list of skills

        # fetch all grade level
        result = list()
        params = dict(self.request.query_params)
        grade_param = params.get("grade", list())
        subject_param = params.get("subject", list())
        skill_count = params.get("skill_count", list())

        # get standard or default to Slate Standard
        standard = params.get(
            "standard",
            [str(models.Standard.objects.get(name="Slate Merged Curriculum").id)],
        )

        if len(skill_count) > 0:
            skill_count = True if skill_count[0].lower() in ["True", "true"] else False

        else:
            skill_count = True

        if len(grade_param) > 0:
            grade_qs = models.Grade.objects.filter(
                id__in=grade_param,
                standard__id__in=standard,
            ).order_by("sequence__number")
        else:
            # Find all grade in standards
            grade_qs = models.Grade.objects.filter(standard__id__in=standard).order_by(
                "sequence__number"
            )

        for grade in grade_qs:
            _dict = {}

            # set grade
            _dict["grade"] = serializers.ResponseSummarySerializer(grade).data
            _dict["subject"] = list()

            # Subjects in grade is provided
            if len(subject_param) > 0:
                subjects_qs = models.Subject.objects.filter(
                    id__in=subject_param,
                    grade__id=str(grade.id),
                    standard__id__in=standard,
                ).order_by(
                    "sequence__number",
                    "sequence__label",
                )

                for subject in subjects_qs:
                    sub = serializers.ResponseSummarySerializer(subject).data
                    sub["units"] = list()

                    for unit in models.Unit.objects.filter(
                        subject__id__in=[str(subject.id)],
                        # grade__id=str(grade.id),
                        # standard__id__in=standard
                    ):
                        _unit = serializers.ResponseSerializer(unit).data
                        _unit["skils"] = [
                            serializers.ResponseSerializer(skill).data
                            for skill in models.Skill.objects.filter(
                                unit__id__in=[str(unit.id)],
                                # subject__id__in=[str(subject.id)],
                                # grade__id__in=[str(grade.id)],
                                # standard__id__in=[str(standard)]
                            )
                        ]

                        sub["units"].append(_unit)
                    _dict["subject"].append(sub)

            else:
                subjects_qs = models.Subject.objects.filter(
                    grade__id=str(grade.id), standard__id__in=standard
                ).order_by(
                    "sequence__number",
                    "sequence__label",
                )

                for subject in subjects_qs:
                    sub = serializers.ResponseSummarySerializer(subject).data
                    if skill_count:
                        count = models.Skill.objects.filter(
                            subject__id=str(subject.id)
                        ).count()
                        sub["skill_count"] = count
                    else:
                        sub["skills"] = [
                            serializers.ResponseSummarySerializer(skill).data
                            for skill in models.Skill.objects.filter(
                                grade__id=str(grade.id),
                                standard__id__in=standard,
                                subject__id=str(subject.id),
                            ).order_by(
                                "sequence__number",
                                "sequence__label",
                                "unit__sequence__number",
                                "unit__sequence__label",
                                "subject__sequence__number",
                                "subject__sequence__label",
                                "grade__sequence__numbergrade__sequence__label",
                            )
                        ]
                    _dict["subject"].append(sub)

            result.append(_dict)
        return Response(result)


# class GetSubjectSkill(generics.ListAPIView):


#     def list(self, request, *args, **kwargs):
#         standard_id = kwargs.get("standard_id")
#         grade_id = kwargs.get("grade_id")

#         standard = get_object_or_404(models.Standard, id=str(standard_id))

#         grade_qs = models.Grade.objects.filter(
#             id=grade_id, standard__id=str(standard.id),
#         )

#         result = list()
#         if grade_qs.exists():
#             _dict = dict()
#             _dict["grade"] = serializers.ResponseSummarySerializer(grade_qs.first()).data
#             _dict["subject"] = list()
#             subjects = models.Subject.objects.filter(
#                 grade__id__in=[str(grade_qs.first().id)],
#                 standard__id=str(standard.id),
#             ).order_by("grade__sequence__number", "grade__sequence__label")

#             for subject in subjects:
#                 sub_dict = serializers.ResponseSummarySerializer(subject).data

#                 sub_dict["skills"] =

#                 _dict["subject"].append(sub_dict)


#             result.append(_dict)


#         return Response(result)
