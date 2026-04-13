from rest_framework import serializers

from .models import Studio,Genre,Movie,MovieImage



class MovieImageSerializer(serializers.ModelSerializer):
    class Meta:
        model=MovieImage
        fields='__all__'


class StudioSerializer(serializers.ModelSerializer):
    movies=serializers.StringRelatedField(many=True)
    # StringRelatedField tek studionu deyilde api-da butun ozelliklerini getirmesi ucun istifade olunur 
    class Meta:
        model = Studio
        fields = '__all__'


class GenreSerializer(serializers.ModelSerializer):
    movies=serializers.StringRelatedField(many=True)
    class Meta:
        model = Genre
        fields = '__all__'



class MovieSerializer(serializers.ModelSerializer):
    studio = StudioSerializer(read_only=True)
    genres = GenreSerializer(many=True, read_only=True)
    studio_id = serializers.IntegerField(write_only=True)
    genres_ids = serializers.ListField(write_only=True, source='genres')
    movie_images=MovieImageSerializer(many=True,read_only=True, source='movieimage_set')


    class Meta:
        model = Movie
        fields = '__all__'

