from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import FAQViewSet, CategoryViewSet, TagViewSet

router = DefaultRouter()
router.register(r'faqs', FAQViewSet, basename='faq')
router.register(r'categories', CategoryViewSet)
router.register(r'tags', TagViewSet)

urlpatterns = [
    path('', include(router.urls)),
]