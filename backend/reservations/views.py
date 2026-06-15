from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from django.db.models import Q
from .models import Reservation
from .serializers import ReservationSerializer, CreateReservationSerializer
from .services import create_reservation, has_conflict


class ReservationViewSet(viewsets.ModelViewSet):
    serializer_class = ReservationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        queryset = Reservation.objects.select_related(
            'room', 'room__building', 'user', 'created_by', 'approved_by'
        ).prefetch_related('room__equipment')

        # Secretariado e Admin veem todas as reservas
        if user.role and user.role.can_approve_reservations:
            base_queryset = queryset
        else:
            # Utilizadores normais veem apenas as suas reservas
            base_queryset = queryset.filter(
                Q(user=user) | Q(created_by=user)
            )

        status_filter = self.request.query_params.get('status')
        if status_filter:
            base_queryset = base_queryset.filter(status=status_filter)

        room = self.request.query_params.get('room')
        if room:
            base_queryset = base_queryset.filter(room_id=room)

        start_date = self.request.query_params.get('start_date')
        if start_date:
            base_queryset = base_queryset.filter(start_time__date__gte=start_date)

        end_date = self.request.query_params.get('end_date')
        if end_date:
            base_queryset = base_queryset.filter(end_time__date__lte=end_date)

        return base_queryset

    def create(self, request):
        serializer = CreateReservationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # Verificar conflitos
        if has_conflict(
            serializer.validated_data['room'],
            serializer.validated_data['start_time'],
            serializer.validated_data['end_time']
        ):
            return Response(
                {'error': 'Conflito de horário com reserva existente'},
                status=status.HTTP_409_CONFLICT
            )

        reservation = create_reservation(
            user=request.user,
            room=serializer.validated_data['room'],
            start=serializer.validated_data['start_time'],
            end=serializer.validated_data['end_time'],
            purpose=serializer.validated_data['purpose']
        )

        return Response(ReservationSerializer(reservation).data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['get'])
    def my_reservations(self, request):
        reservations = self.get_queryset().filter(
            Q(user=request.user) | Q(created_by=request.user)
        )
        serializer = self.get_serializer(reservations, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        reservation = self.get_object()

        if not request.user.role or not request.user.role.can_approve_reservations:
            return Response({'error': 'Sem permissão'}, status=status.HTTP_403_FORBIDDEN)

        reservation.status = 'confirmed'
        reservation.approved_by = request.user
        reservation.save()

        return Response(ReservationSerializer(reservation).data)

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        reservation = self.get_object()
        reason = request.data.get('reason', '')

        if not request.user.role or not request.user.role.can_approve_reservations:
            return Response({'error': 'Sem permissão'}, status=status.HTTP_403_FORBIDDEN)

        reservation.status = 'rejected'
        reservation.rejection_reason = reason
        reservation.approved_by = request.user
        reservation.save()

        return Response(ReservationSerializer(reservation).data)

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        reservation = self.get_object()

        if reservation.user != request.user and reservation.created_by != request.user:
            if not request.user.role or not request.user.role.can_approve_reservations:
                return Response({'error': 'Sem permissão'}, status=status.HTTP_403_FORBIDDEN)

        reservation.status = 'cancelled'
        reservation.save()

        return Response(ReservationSerializer(reservation).data)
