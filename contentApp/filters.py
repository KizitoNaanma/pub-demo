import django_filters
from django.db.models import QuerySet

from . import models


class StandardFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(method="filter_search")

    class Meta:
        model = models.Standard
        fields = ["search"]

    def filter_search(self, queryset, name, value):
        return queryset.filter(name__icontains=value)


class GradeFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(method="filter_search")
    standard = django_filters.CharFilter(method="filter_standard")

    class Meta:
        model = models.Grade
        fields = [
            "search",
            "standard",
        ]

    def filter_search(self, queryset, name, value):
        return queryset.filter(name__icontains=value)

    def filter_standard(self, queryset, name, value):
        query = dict(self.data).get("standard")
        queryset = queryset.filter(standard__id__in=query).order_by(
            "sequence__number",
            "sequence__label",
            "standard__sequence__number",
            "standard__sequence__label",
        )
        return queryset


class SubjectFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(method="filter_search")
    standard = django_filters.CharFilter(method="filter_standard")
    grade = django_filters.CharFilter(method="filter_grade")

    class Meta:
        model = models.Subject
        fields = ["search", "standard", "grade"]

    def filter_search(self, queryset: QuerySet[models.Subject], name: str, value: str):
        return queryset.filter(name__icontains=value)

    def filter_standard(
        self, queryset: QuerySet[models.Subject], name: str, value: str
    ):
        return queryset.filter(standard__id=value).order_by(
            "sequence__number",
            "sequence__label",
            "standard__sequence__number",
            "standard__sequence__label",
        )

    def filter_grade(self, queryset: QuerySet[models.Subject], name: str, value: str):
        return queryset.filter(grade__id=value).order_by(
            "sequence__number",
            "sequence__label",
            "grade__sequence__number",
            "grade__sequence__label",
            "standard__sequence__number",
            "standard__sequence__label",
        )


class ThemeFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(method="filter_search")
    standard = django_filters.CharFilter(method="filter_standard")
    grade = django_filters.CharFilter(method="filter_grade")
    subject = django_filters.CharFilter(method="filter_subject")

    class Meta:
        model = models.Theme
        fields = ["search", "standard", "grade", "subject"]

    def filter_search(self, queryset: QuerySet[models.Theme], name: str, value: str):
        return queryset.filter(name__icontains=value)

    def filter_standard(self, queryset: QuerySet[models.Theme], name: str, value: str):
        query = dict(self.data).get("standard")
        queryset = queryset.filter(standard__id__in=query).order_by(
            "sequence__number",
            "sequence__label",
            "standard__sequence__number",
            "standard__sequence__label",
        )
        return queryset

    def filter_grade(self, queryset: QuerySet[models.Theme], name: str, value: str):
        query = dict(self.data).get("grade")
        queryset = queryset.filter(grade__id__in=query).order_by(
            "sequence__number",
            "sequence__label",
            "grade__sequence__number",
            "grade__sequence__label",
            "standard__sequence__number",
            "standard__sequence__label",
        )
        return queryset

    def filter_subject(self, queryset: QuerySet[models.Theme], name: str, value: str):
        query = dict(self.data).get("subject")
        queryset = queryset.filter(subject__id__in=query).order_by(
            "sequence__number",
            "sequence__label",
            "subject__sequence__number",
            "subject__sequence__label",
            "grade__sequence__number",
            "grade__sequence__label",
            "standard__sequence__number",
            "standard__sequence__label",
        )

        return queryset


class UnitFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(method="filter_search")
    standard = django_filters.CharFilter(method="filter_standard")
    grade = django_filters.CharFilter(method="filter_grade")
    subject = django_filters.CharFilter(method="filter_subject")
    theme = django_filters.CharFilter(method="filter_theme")

    class Meta:
        model = models.Unit
        fields = ["search", "standard", "grade", "subject"]

    def filter_search(self, queryset: QuerySet[models.Theme], name: str, value: str):
        return queryset.filter(name__icontains=value)

    def filter_standard(self, queryset: QuerySet[models.Theme], name: str, value: str):
        query = dict(self.data).get("standard")
        queryset = queryset.filter(standard__id__in=query).order_by(
            "sequence__number",
            "sequence__label",
            "standard__sequence__number",
            "standard__sequence__label",
        )
        return queryset

    def filter_grade(self, queryset: QuerySet[models.Theme], name: str, value: str):
        query = dict(self.data).get("grade")
        queryset = queryset.filter(grade__id__in=query).order_by(
            "sequence__number",
            "sequence__label",
            "grade__sequence__number",
            "grade__sequence__label",
            "standard__sequence__number",
            "standard__sequence__label",
        )
        return queryset

    def filter_subject(self, queryset: QuerySet[models.Theme], name: str, value: str):
        query = dict(self.data).get("subject")
        queryset = queryset.filter(subject__id__in=query).order_by(
            "sequence__number",
            "sequence__label",
            "subject__sequence__number",
            "subject__sequence__label",
            "grade__sequence__number",
            "grade__sequence__label",
            "standard__sequence__number",
            "standard__sequence__label",
        )

        return queryset

    def filter_theme(self, queryset: QuerySet[models.Theme], name: str, value: str):
        query = dict(self.data).get("theme")
        queryset = queryset.filter(theme__id__in=query).order_by(
            "sequence__number",
            "sequence__label",
            "subject__sequence__number",
            "subject__sequence__label",
            "grade__sequence__number",
            "grade__sequence__label",
            "standard__sequence__number",
            "standard__sequence__label",
        )

        return queryset


class SkillFilter(django_filters.FilterSet):
    search = django_filters.CharFilter(method="filter_search")
    standard = django_filters.CharFilter(method="filter_standard")
    grade = django_filters.CharFilter(method="filter_grade")
    subject = django_filters.CharFilter(method="filter_subject")
    unit = django_filters.CharFilter(method="filter_unit")
    code = django_filters.CharFilter(method="filter_code")

    class Meta:
        model = models.Skill
        fields = [
            "search",
            "standard",
            "grade",
            "subject",
            "unit",
        ]

    def filter_search(self, queryset, name, value):
        return queryset.filter(name__icontains=value)

    def filter_standard(self, queryset, name, value):
        query = dict(self.data).get("standard")
        queryset = queryset.filter(standard__id__in=query).order_by(
            "sequence__number",
            "sequence__label",
            "standard__sequence__number",
            "standard__sequence__label",
        )
        return queryset

    def filter_grade(self, queryset, name, value):
        query = dict(self.data).get("grade")
        queryset = queryset.filter(grade__id__in=query).order_by(
            "sequence__number",
            "sequence__label",
            "grade__sequence__number",
            "grade__sequence__label",
            "standard__sequence__number",
            "standard__sequence__label",
        )
        return queryset

    def filter_subject(self, queryset, name, value):
        query = dict(self.data).get("subject")
        queryset = queryset.filter(subject__id__in=query).order_by(
            "sequence__number",
            "sequence__label",
            "subject__sequence__number",
            "subject__sequence__label",
            "grade__sequence__number",
            "grade__sequence__label",
            "standard__sequence__number",
            "standard__sequence__label",
        )

        return queryset

    def filter_unit(self, queryset, name, value):
        query = dict(self.data).get("unit")
        queryset = queryset.filter(unit__id__in=query).order_by(
            "sequence__number",
            "sequence__label",
            "unit__sequence__number",
            "unit__sequence__label",
            "subject__sequence__number",
            "subject__sequence__label",
            "grade__sequence__number",
            "grade__sequence__label",
            "standard__sequence__number",
            "standard__sequence__label",
        )

        return queryset

    def filter_code(self, queryset, name, value):
        query = dict(self.data).get("code")
        queryset = queryset.filter(code__icontains=query).order_by(
            "sequence__number",
            "sequence__label",
            "unit__sequence__number",
            "unit__sequence__label",
            "subject__sequence__number",
            "subject__sequence__label",
            "grade__sequence__number",
            "grade__sequence__label",
            "standard__sequence__number",
            "standard__sequence__label",
        )

        return queryset
