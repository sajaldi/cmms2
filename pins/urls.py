from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import DocumentViewSet, AreaViewSet, PinViewSet, UserViewSet
from .viewer_views import DocumentViewerView

router = DefaultRouter()
router.register(r'documents', DocumentViewSet)
router.register(r'areas', AreaViewSet)
router.register(r'pins', PinViewSet)
router.register(r'users', UserViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('viewer/<int:pk>/', DocumentViewerView.as_view(), name='document-viewer'),
]