from django_filters import rest_framework as filters
from .models import Movie

class MovieFilter(filters.FilterSet):
    min_imdb=filters.NumberFilter(field_name='imdb',lookup_expr='gt')
    min_release=filters.DateFilter(field_name='release',lookup_expr='gt')

    class Meta:
        model:Movie
        fields=['local']



