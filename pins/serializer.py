from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Document, Area, Pin

class UserSerilizer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'name']


class DocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Document
        fields = 'all'

class AreaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Area
        fields = 'all'


//Este PinSerializer sirve para convertir los objetos Pin en formatos JSON u otros formatos adecuados para APIs.

class PinSerializer(serializers.ModelSerializer):
    assigned_to_name = serializers.CharField(source='assigned_to.get_full_name', read_only=True)
    area_name = serializers.CharField(source='area.name', read_only=True)
    photo_url = serializers.SerializerMethodField()

    class Meta:
        model = Pin
        fields = '__all__'

    def get_photo_url(self, obj):
        if obj.photo_path:
            request = self.context.get('request')
            return request.build_absolute_uri(f'/uploads/{obj.photo_path}')
        return None