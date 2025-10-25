from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Document, Area, Pin

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'first_name', 'last_name', 'email']

class DocumentSerializer(serializers.ModelSerializer):
    file_url = serializers.SerializerMethodField(read_only=True)
    
    class Meta:
        model = Document
        fields = ['id', 'filename', 'file', 'filepath', 'mimetype', 'file_url', 'created_at']
        read_only_fields = ['filename', 'filepath', 'mimetype', 'file_url']

    def get_file_url(self, obj):
        if obj.file:
            request = self.context.get('request')
            if request is not None:
                return request.build_absolute_uri(obj.file.url)
            return obj.file.url
        return None

    def create(self, validated_data):
        """
        Crear un nuevo documento con el archivo subido.
        """
        instance = Document.objects.create(
            file=validated_data['file']
        )
        # El modelo Document.save() se encargará de establecer filename, filepath y mimetype
        return instance

class AreaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Area
        fields = ['id', 'document', 'name', 'x', 'y', 'width', 'height', 'created_at']

class PinSerializer(serializers.ModelSerializer):
    assigned_to = UserSerializer(read_only=True)
    
    class Meta:
        model = Pin
        fields = [
            'id', 'document', 'area', 'x', 'y', 
            'comment', 'photo_path', 'is_task', 
            'title', 'start_date', 'end_date', 
            'progress', 'assigned_to', 'pin_type'
        ]