from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import WaitlistViewSet

router = DefaultRouter()
router.register(r'waitlist', WaitlistViewSet, basename='waitlist')

urlpatterns = [
    path('', include(router.urls)),
]
