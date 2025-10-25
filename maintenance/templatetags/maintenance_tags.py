from django import template
from django.urls import reverse

register = template.Library()

@register.inclusion_tag('admin/maintenance/calendar_link.html')
def calendar_link():
    calendar_url = reverse('admin:maintenance_calendario_mp')
    return {'calendar_url': calendar_url}