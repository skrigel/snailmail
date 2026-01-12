from django.shortcuts import render
from rest_framework import viewsets
from rest_framework.decorators import api_view, permission_classes, action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import DailyStat, HourlyActivity
from .serializers import DailyStatSerializer, HourlyActivitySerializer
from .tasks import calculate_daily_stats
from datetime import datetime, timedelta

class DailyStatViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Read-only API endpoint for daily email statistics.
    Users can only see their own stats.
    """
    serializer_class = DailyStatSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # Only return stats for the current user
        return DailyStat.objects.filter(owner=self.request.user).order_by('-date')
    

class HourlyActivityViewSet(viewsets.ReadOnlyModelViewSet):
    """
    Read-only API endpoint for hourly email statistics.
    Users can only see their own stats.
    """
    serializer_class = HourlyActivitySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # Only return stats for the current user
        queryset = HourlyActivity.objects.filter(owner=self.request.user).order_by('-date', 'hour')

        # TODO: update date filtering
        start_date = self.request.query_params.get('start_date', None)
        end_date = self.request.query_params.get('end_date', None)
        if start_date:
            queryset = queryset.filter(date__gte=start_date)
        if end_date:
            queryset = queryset.filter(date__lte=end_date)

        return queryset
    
    @action(detail=False, methods=['get'])
    def today(self, request):

        today = datetime.now().date()
        hourly_data = HourlyActivity.objects.filter(
            owner=request.owner,
            date=today
        ).order_by("hour")

        serializer = self.get_serializer(hourly_data, many=True)
        return Response(serializer.data)

        return request
    
    @action(detail=False, methods=['get'])
    def last_7_days(self, request):
        """Get hourly activity for the last 7 days"""
    
        today = datetime.now().date()
        start_date = today - timedelta(days=7)
        hourly_data = HourlyActivity.objects.filter(
            owner=request.owner,
            date__gte=start_date,
            date__lte=today
        ).order_by('date',"hour")

        serializer = self.get_serializer(hourly_data, many=True)
        return Response(serializer.data)
    


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def trigger_stats_calculation(request):
    """
    API endpoint to trigger daily stats calculation.
    """
    days = request.data.get('days', 30)

    # Queue the Celery task
    task = calculate_daily_stats.delay(request.user.id, days=days)

    return Response({
        "success": True,
        "message": f"Stats calculation queued for last {days} days",
        "task_id": task.id
    })

