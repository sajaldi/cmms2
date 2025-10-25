from django.views.generic import DetailView
from django.shortcuts import render, get_object_or_404
from .models import Document

class DocumentViewerView(DetailView):
    model = Document
    template_name = 'pins/viewer.html'
    context_object_name = 'document'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        return context