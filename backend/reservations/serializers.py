# backend/reservations/serializers.py
from rest_framework import serializers
from .models import Reservation, WaitlistEntry, Notification
from rooms.serializers import RoomSerializer
from users.serializers import UserSerializer


class ReservationSerializer(serializers.ModelSerializer):
    room_details = RoomSerializer(source='room', read_only=True)
    user_details = UserSerializer(source='user', read_only=True)
    created_by_details = UserSerializer(source='created_by', read_only=True)
    approved_by_details = UserSerializer(source='approved_by', read_only=True)
    date = serializers.DateField(source='start_time.date', read_only=True)
    start_hour = serializers.TimeField(source='start_time.time', format='%H:%M', read_only=True)
    end_hour = serializers.TimeField(source='end_time.time', format='%H:%M', read_only=True)

    class Meta:
        model = Reservation
        fields = [
            'id', 'room', 'room_details', 'user', 'user_details', 'start_time', 'end_time',
            'purpose', 'status', 'created_by', 'created_by_details', 'approved_by',
            'approved_by_details', 'rejection_reason', 'created_at', 'updated_at',
            'pending_expires_at', 'date', 'start_hour', 'end_hour'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'status', 'pending_expires_at']


class CreateReservationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reservation
        fields = ['room', 'start_time', 'end_time', 'purpose']

    def validate(self, data):
        if data['start_time'] >= data['end_time']:
            raise serializers.ValidationError("End time must be after start time")

        if (data['end_time'] - data['start_time']).total_seconds() < 1800:
            raise serializers.ValidationError("Reservation must be at least 30 minutes")

        return data


class UpdateReservationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reservation
        fields = ['start_time', 'end_time', 'purpose']


class WaitlistEntrySerializer(serializers.ModelSerializer):
    user_details = UserSerializer(source='user', read_only=True)

    class Meta:
        model = WaitlistEntry
        fields = ['id', 'reservation', 'user', 'user_details', 'created_at', 'notified_at', 'accepted']
        read_only_fields = ['id', 'created_at']


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ['id', 'user', 'message', 'type', 'is_read', 'created_at']
        read_only_fields = ['id', 'created_at']
