# backend/waitlist/serializers.py
from rest_framework import serializers
from .models import WaitlistEntry
from users.serializers import UserSerializer


class WaitlistEntrySerializer(serializers.ModelSerializer):
    user_details = UserSerializer(source='user', read_only=True)

    class Meta:
        model = WaitlistEntry
        fields = ['id', 'reservation', 'user', 'user_details', 'created_at', 'notified', 'accepted']
        read_only_fields = ['id', 'user', 'created_at', 'notified', 'accepted']
