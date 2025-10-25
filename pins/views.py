import os
from rest_framework import viewsets, status, serializers
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.permissions import AllowAny
from django.shortcuts import get_object_or_404
from .models import Document, Area, Pin
from .serializers import DocumentSerializer, AreaSerializer, PinSerializer, UserSerializer
from django.contrib.auth.models import User

# ViewSets definen la lógica de las vistas para los modelos, manejando operaciones CRUD y acciones personalizadas.

class UserViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [AllowAny]


# DocumentViewSet maneja la carga de documentos y la obtención de pines y áreas asociadas.
class DocumentViewSet(viewsets.ModelViewSet):
    queryset = Document.objects.all()
    serializer_class = DocumentSerializer
    parser_classes = (MultiPartParser, FormParser)
    permission_classes = [AllowAny]  # Para desarrollo

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context
    permission_classes = [AllowAny]

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        print("Document file path:", instance.file.path if instance.file else "No file")
        print("Document file name:", instance.file.name if instance.file else "No name")
        print("Document file url:", instance.file.url if instance.file else "No url")
        serializer = self.get_serializer(instance, context={'request': request})
        data = serializer.data
        print("Document data being sent:", data)
        return Response(data)

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        serializer = self.get_serializer(queryset, many=True, context={'request': request})
        return Response(serializer.data)

    def perform_create(self, serializer):
        file_obj = self.request.FILES.get('file')
        if not file_obj:
            raise serializers.ValidationError({'file': 'No file was submitted'})

        # Crear el directorio si no existe
        upload_dir = os.path.join('media', 'uploads')
        if not os.path.exists(upload_dir):
            os.makedirs(upload_dir)

        # Construir la ruta del archivo
        filename = file_obj.name
        filepath = os.path.join('uploads', filename)
        full_path = os.path.join('media', filepath)

        # Guardar el archivo
        with open(full_path, 'wb+') as destination:
            for chunk in file_obj.chunks():
                destination.write(chunk)

        # Guardar el documento en la base de datos
        serializer.save(
            filename=filename,
            filepath=filepath,
            mimetype=file_obj.content_type,
            url=f'/media/{filepath}'  # URL para acceder al archivo
        )

    @action(detail=True, methods=['get'])
    def pins(self, request, pk=None):
        document = self.get_object()
        pins = Pin.objects.filter(document=document)
        serializer = PinSerializer(pins, many=True, context={'request': request})
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def areas(self, request, pk=None):
        document = self.get_object()
        areas = Area.objects.filter(document=document)
        serializer = AreaSerializer(areas, many=True)
        return Response(serializer.data)


# AreaViewSet maneja las operaciones CRUD para las áreas dentro de los documentos.
class AreaViewSet(viewsets.ModelViewSet):
    queryset = Area.objects.all()
    serializer_class = AreaSerializer
    permission_classes = [AllowAny]  # Para desarrollo
    permission_classes = [AllowAny]


# PinViewSet maneja las operaciones CRUD para los pines, incluyendo la carga y eliminación de fotos asociadas.
class PinViewSet(viewsets.ModelViewSet):
    queryset = Pin.objects.all()
    serializer_class = PinSerializer
    permission_classes = [AllowAny]  # Para desarrollo
    parser_classes = (MultiPartParser, FormParser)
    permission_classes = [AllowAny]

    def perform_create(self, serializer):
        photo = self.request.FILES.get('photo')
        if photo:
            photo_path = f'uploads/pin_photos/{photo.name}'
            with open(photo_path, 'wb+') as destination:
                for chunk in photo.chunks():
                    destination.write(chunk)
            serializer.save(photo_path=f'pin_photos/{photo.name}')
        else:
            serializer.save()

    def perform_update(self, serializer):
        instance = self.get_object()
        photo = self.request.FILES.get('photo')
        remove_photo = self.request.data.get('removePhoto') == 'true'

        if remove_photo:
            if instance.photo_path:
                # Eliminar el archivo físico
                try:
                    os.remove(os.path.join('uploads', instance.photo_path))
                except:
                    pass
            serializer.save(photo_path=None)
        elif photo:
            photo_path = f'uploads/pin_photos/{photo.name}'
            with open(photo_path, 'wb+') as destination:
                for chunk in photo.chunks():
                    destination.write(chunk)
            serializer.save(photo_path=f'pin_photos/{photo.name}')
        else:
            serializer.save()