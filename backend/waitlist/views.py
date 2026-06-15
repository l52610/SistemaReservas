# backend/waitlist/views.py
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import WaitlistEntry
from .serializers import WaitlistEntrySerializer


class WaitlistViewSet(viewsets.ModelViewSet):
    queryset = WaitlistEntry.objects.all()
    serializer_class = WaitlistEntrySerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        queryset = WaitlistEntry.objects.select_related('reservation', 'user')
        reservation_id = self.request.query_params.get('reservation')
        if reservation_id:
            queryset = queryset.filter(reservation_id=reservation_id)

        if user.role and user.role.can_approve_reservations:
            return queryset
        return queryset.filter(user=user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def accept(self, request, pk=None):
        entry = self.get_object()
        
        if entry.user != request.user:
            return Response(
                {'error': 'Not authorized'},
                status=status.HTTP_403_FORBIDDEN
            )
        
        entry.accepted = True
        entry.save()
        
        # Criar reserva a partir da waitlist
        from reservations.models import Reservation
        from reservations.services import create_reservation
        
        reservation = create_reservation(
            user=entry.user,
            room=entry.reservation.room,
            start=entry.reservation.start_time,
            end=entry.reservation.end_time,
            purpose=entry.reservation.purpose
        )
        
        return Response({'message': 'Reserva criada com sucesso', 'reservation_id': reservation.id})
