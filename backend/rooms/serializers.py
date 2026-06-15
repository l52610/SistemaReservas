# backend/rooms/serializers.py
from rest_framework import serializers
from .models import Building, Equipment, Room


class BuildingSerializer(serializers.ModelSerializer):
    room_count = serializers.IntegerField(source='rooms.count', read_only=True)

    class Meta:
        model = Building
        fields = ['id', 'name', 'address', 'room_count', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class EquipmentSerializer(serializers.ModelSerializer):
    usage_count = serializers.IntegerField(source='rooms.count', read_only=True)

    class Meta:
        model = Equipment
        fields = ['id', 'name', 'icon', 'usage_count', 'created_at']
        read_only_fields = ['id', 'created_at']


class RoomSerializer(serializers.ModelSerializer):
    building_name = serializers.CharField(source='building.name', read_only=True)
    equipment_details = EquipmentSerializer(source='equipment', many=True, read_only=True)
    equipment_ids = serializers.PrimaryKeyRelatedField(
        queryset=Equipment.objects.all(), source='equipment', write_only=True, many=True, required=False
    )

    class Meta:
        model = Room
        fields = ['id', 'name', 'building', 'building_name', 'capacity', 'room_type',
                  'equipment', 'equipment_details', 'equipment_ids', 'is_active',
                  'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class RoomAvailabilitySerializer(serializers.Serializer):
    date = serializers.DateField()
    start_time = serializers.TimeField(required=False)
    end_time = serializers.TimeField(required=False)
