# backend/rooms/views.py
from rest_framework import viewsets, permissions, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from datetime import datetime, timedelta
from .models import Building, Equipment, Room
from .serializers import BuildingSerializer, EquipmentSerializer, RoomSerializer, RoomAvailabilitySerializer


class BuildingViewSet(viewsets.ModelViewSet):
    queryset = Building.objects.all()
    serializer_class = BuildingSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ['name']
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAdminUser()]
        return super().get_permissions()


class EquipmentViewSet(viewsets.ModelViewSet):
    queryset = Equipment.objects.all()
    serializer_class = EquipmentSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter]
    search_fields = ['name']
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAdminUser()]
        return super().get_permissions()


class RoomViewSet(viewsets.ModelViewSet):
    queryset = Room.objects.filter(is_active=True)
    serializer_class = RoomSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['building', 'room_type', 'capacity']
    search_fields = ['name']
    ordering_fields = ['name', 'capacity', 'building__name']

    def get_queryset(self):
        queryset = Room.objects.filter(is_active=True).select_related('building').prefetch_related('equipment')

        min_capacity = self.request.query_params.get('minCapacity') or self.request.query_params.get('min_capacity')
        if min_capacity:
            queryset = queryset.filter(capacity__gte=min_capacity)

        room_name = self.request.query_params.get('room')
        if room_name:
            queryset = queryset.filter(name__icontains=room_name)

        building = self.request.query_params.get('building')
        if building:
            if str(building).isdigit():
                queryset = queryset.filter(building_id=building)
            else:
                queryset = queryset.filter(building__name__iexact=building)

        room_types = self.request.query_params.getlist('roomTypes') or self.request.query_params.getlist('room_type')
        if room_types:
            queryset = queryset.filter(room_type__in=room_types)

        equipment = self.request.query_params.getlist('equipment')
        if equipment:
            queryset = queryset.filter(equipment__name__in=equipment).distinct()

        return queryset
    
    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [permissions.IsAdminUser()]
        return super().get_permissions()
    
    @action(detail=True, methods=['get'])
    def availability(self, request, pk=None):
        room = self.get_object()
        serializer = RoomAvailabilitySerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        
        date = serializer.validated_data['date']
        start_time = serializer.validated_data.get('start_time')
        end_time = serializer.validated_data.get('end_time')
        
        # Buscar reservas existentes para esta sala no dia
        from reservations.models import Reservation
        
        day_start = datetime.combine(date, datetime.min.time())
        day_end = day_start + timedelta(days=1)
        
        reservations = Reservation.objects.filter(
            room=room,
            status__in=['confirmed', 'pending'],
            start_time__lt=day_end,
            end_time__gt=day_start
        )
        
        # Gerar slots de 30 minutos
        slots = []
        current = datetime.combine(date, datetime.min.time().replace(hour=8))
        end = datetime.combine(date, datetime.min.time().replace(hour=22))
        
        while current < end:
            slot_end = current + timedelta(minutes=30)
            
            # Verificar se slot está ocupado
            is_occupied = False
            for res in reservations:
                if res.start_time < slot_end and res.end_time > current:
                    is_occupied = True
                    break
            
            slots.append({
                'start': current.time().strftime('%H:%M'),
                'end': slot_end.time().strftime('%H:%M'),
                'available': not is_occupied
            })
            
            current = slot_end
        
        return Response({
            'room': RoomSerializer(room).data,
            'date': date,
            'slots': slots
        })
