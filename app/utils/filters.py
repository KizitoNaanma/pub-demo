from django_filters.rest_framework import DjangoFilterBackend, DateFromToRangeFilter
from rest_framework import generics
import django_filters
from app.models import Book


class BookFilter(django_filters.FilterSet):
    publication_date = DateFromToRangeFilter()

    level = django_filters.CharFilter(
        method='level_filter'
    )

    categories = django_filters.CharFilter(
        method='categories_filter'
    )
    

    class Meta:
        model = Book
        fields = ['curriculum', 'subject', 'level', 'categories', 'format', 'name', 'author', 'illustrator', 'publisher', 'publication_date']

    
    def level_filter(self, queryset, value):
        return queryset.objects.filter(level__icontains=value)
    
    def categories_filter(self, queryset, value):
        return queryset.objects.filter(categories__icontains=value)