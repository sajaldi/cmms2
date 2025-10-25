from django.db import models
from django.contrib.auth.models import User

def document_file_path(instance, filename):
    """Genera la ruta para guardar el documento"""
    from django.utils.text import slugify
    import os
    # Obtener la extensión del archivo
    ext = os.path.splitext(filename)[1].lower()
    # Crear un nombre de archivo seguro
    name = os.path.splitext(filename)[0]
    safe_name = slugify(name)
    # Retornar la ruta completa
    return f'documents/{safe_name}{ext}'

class Document(models.Model):
    filename = models.CharField(max_length=255, blank=True)
    file = models.FileField(upload_to=document_file_path)
    filepath = models.CharField(max_length=255, blank=True)
    mimetype = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if self.file:
            if not self.filename:
                self.filename = self.file.name
            self.filepath = self.file.name
            
            # Detectar el tipo MIME si no está establecido
            if not self.mimetype:
                import magic
                mime = magic.Magic(mime=True)
                try:
                    self.mimetype = mime.from_buffer(self.file.read())
                    self.file.seek(0)  # Rebobinar el archivo después de leerlo
                except Exception:
                    self.mimetype = 'application/octet-stream'
                    
        super().save(*args, **kwargs)

    def __str__(self):
        return self.filename

    class Meta:
        ordering = ['-created_at']

class Area(models.Model):
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name='areas')
    name = models.CharField(max_length=255)
    x = models.FloatField()
    y = models.FloatField()
    width = models.FloatField()
    height = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.document.filename}"

    class Meta:
        ordering = ['-created_at']

class Pin(models.Model):
    PIN_TYPES = [
        ('normal', 'Normal'),
        ('task', 'Tarea'),
        ('step', 'Paso'),
    ]

    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name='pins')
    area = models.ForeignKey(Area, on_delete=models.SET_NULL, null=True, blank=True, related_name='pins')
    x = models.FloatField()
    y = models.FloatField()
    comment = models.TextField(null=True, blank=True)
    photo_path = models.CharField(max_length=255, null=True, blank=True)
    is_task = models.BooleanField(default=False)
    title = models.CharField(max_length=255, null=True, blank=True)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    progress = models.IntegerField(default=0)
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_pins')
    pin_type = models.CharField(max_length=10, choices=PIN_TYPES, default='normal')
    step_number = models.IntegerField(null=True, blank=True)
    linked_pin = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='linked_from')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.pin_type} - {self.title or self.comment or 'Sin título'}"

    class Meta:
        ordering = ['created_at']