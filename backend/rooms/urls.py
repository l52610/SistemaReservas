# backend/rooms/urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import BuildingViewSet, EquipmentViewSet, RoomViewSet

router = DefaultRouter()
router.register(r'buildings', BuildingViewSet)
router.register(r'equipment', EquipmentViewSet)
router.register(r'rooms', RoomViewSet)

urlpatterns = [
    path('', include(router.urls)),
]