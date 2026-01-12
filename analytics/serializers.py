from rest_framework import serializers
from .models import DailyStat, HourlyActivity


class DailyStatSerializer(serializers.ModelSerializer):
    """Serializer for daily email statistics"""

    class Meta:
        model = DailyStat
        fields = [
            'id',
            'date',
            'inbox_count',
            'sent_count',
            'work',
            'personal',
            'promotions',
        ]
        read_only_fields = ['id', 'owner']


class HourlyActivitySerializer(serializers.ModelSerializer):
    """Serializer for hourly email activity"""

    class Meta:
        model = HourlyActivity
        fields = ["id",
                  "owner",
                  "date",
                  "hour",
                  "received",
                  "sent"]
        read_only_fields = ['id', 'owner']
