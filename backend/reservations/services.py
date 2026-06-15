from datetime import timedelta
from django.utils import timezone
from .models import Reservation


def auto_confirm_reservations():
    now = timezone.now()

    reservations = Reservation.objects.filter(
        status="pending",
        pending_expires_at__lte=now
    )

    for r in reservations:
        r.status = "confirmed"
        r.save()

def create_reservation(user, room, start, end, purpose):
    needs_manual_approval = bool(
        user.role and user.role.can_approve_reservations is False
    )
    reservation = Reservation.objects.create(
        user=user,
        room=room,
        start_time=start,
        end_time=end,
        purpose=purpose,
        status="pending" if needs_manual_approval else "confirmed",
        created_by=user
    )

    return reservation

def has_conflict(room, start_time, end_time):
    """
    Verifica se já existe uma reserva confirmada
    que se sobreponha ao intervalo pedido
    """

    return Reservation.objects.filter(
        room=room,
        status="confirmed",
        start_time__lt=end_time,
        end_time__gt=start_time
    ).exists()
