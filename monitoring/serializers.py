from rest_framework import serializers
from .models import Device, Reading


class DeviceSerializer(serializers.ModelSerializer):
    latest_reading = serializers.SerializerMethodField()
    
    class Meta:
        model = Device
        fields = ['id', 'name', 'location', 'latest_reading']
    
    def get_latest_reading(self, obj):
        latest = obj.readings.first()
        if latest:
            return {
                'timestamp': latest.timestamp,
                'power': latest.power,
                'status': latest.status
            }
        return None


class DeviceSummarySerializer(serializers.ModelSerializer):
    total_readings = serializers.IntegerField()
    average_power = serializers.FloatField()
    max_power = serializers.FloatField()
    min_power = serializers.FloatField()
    status_distribution = serializers.DictField()
    
    class Meta:
        model = Device
        fields = ['id', 'name', 'location', 'total_readings',
                  'average_power', 'max_power', 'min_power', 'status_distribution']


class ReadingBulkSerializer(serializers.Serializer):
    device_name = serializers.CharField(max_length=100)
    timestamp = serializers.DateTimeField()
    power = serializers.FloatField(min_value=0)
    status = serializers.ChoiceField(choices=['OK', 'OFFLINE', 'ERROR'])

