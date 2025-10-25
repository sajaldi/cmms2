from django.db import models

class Document(models.Model):
    title = models.CharField(max_length=255)
    file = models.FileField(upload_to='documents/')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class Pin(models.Model):
    PIN_TYPES = [
        ('normal', 'Normal'),
        ('task', 'Tarea'),
        ('step', 'Paso')
    ]

    document = models.ForeignKey('Document', on_delete=models.CASCADE, related_name='pins')
    x = models.FloatField()
    y = models.FloatField()
    type = models.CharField(max_length=10, choices=PIN_TYPES)
    title = models.CharField(max_length=255, null=True, blank=True)
    comment = models.TextField(null=True, blank=True)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

class Area(models.Model):
    document = models.ForeignKey('Document', on_delete=models.CASCADE, related_name='areas')
    x = models.FloField()
    y = models.FloatField()
    width = models.FloatField()
    height = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)