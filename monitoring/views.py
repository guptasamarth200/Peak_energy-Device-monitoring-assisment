from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Count, Avg, Max, Min
from django.shortcuts import get_object_or_404
from datetime import datetime, timedelta
from django.utils import timezone

from .models import Device, Reading
from .serializers import DeviceSerializer, DeviceSummarySerializer, ReadingBulkSerializer


class DeviceListView(generics.ListAPIView):
    queryset = Device.objects.prefetch_related('readings').all()
    serializer_class = DeviceSerializer


class DeviceSummaryView(APIView):
    def get(self, request, pk):
        device = get_object_or_404(Device, pk=pk)
        
        from_date_str = request.query_params.get('from')
        to_date_str = request.query_params.get('to')
        
        # default to last 30 days
        if not from_date_str and not to_date_str:
            to_date = timezone.now()
            from_date = to_date - timedelta(days=30)
        else:
            try:
                if from_date_str:
                    from_date = timezone.make_aware(
                        datetime.strptime(from_date_str, '%Y-%m-%d')
                    )
                else:
                    from_date = timezone.now() - timedelta(days=30)
                
                if to_date_str:
                    to_date = timezone.make_aware(
                        datetime.strptime(to_date_str, '%Y-%m-%d').replace(
                            hour=23, minute=59, second=59
                        )
                    )
                else:
                    to_date = timezone.now()
                
                if from_date > to_date:
                    return Response(
                        {'error': 'from date must be <= to date'},
                        status=status.HTTP_400_BAD_REQUEST
                    )
            except ValueError as e:
                return Response(
                    {'error': f'Invalid date format. Use YYYY-MM-DD: {str(e)}'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        readings = device.readings.filter(
            timestamp__gte=from_date,
            timestamp__lte=to_date
        )
        
        stats = readings.aggregate(
            total_readings=Count('id'),
            average_power=Avg('power'),
            max_power=Max('power'),
            min_power=Min('power')
        )
        
        status_counts = readings.values('status').annotate(count=Count('status'))
        status_dist = {item['status']: item['count'] for item in status_counts}
        
        if stats['total_readings'] == 0:
            stats['average_power'] = 0.0
            stats['max_power'] = 0.0
            stats['min_power'] = 0.0
        
        data = {
            'id': device.id,
            'name': device.name,
            'location': device.location,
            'total_readings': stats['total_readings'],
            'average_power': stats['average_power'] or 0.0,
            'max_power': stats['max_power'] or 0.0,
            'min_power': stats['min_power'] or 0.0,
            'status_distribution': status_dist
        }
        
        serializer = DeviceSummarySerializer(data)
        return Response(serializer.data)


class BulkReadingCreateView(APIView):
    def post(self, request):
        if not isinstance(request.data, list):
            return Response(
                {'error': 'Request body must be a JSON array'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        serializer = ReadingBulkSerializer(data=request.data, many=True)
        
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        created = 0
        skipped = 0
        
        for item in serializer.validated_data:
            device, _ = Device.objects.get_or_create(name=item['device_name'])
            
            _, was_created = Reading.objects.get_or_create(
                device=device,
                timestamp=item['timestamp'],
                defaults={
                    'power': item['power'],
                    'status': item['status']
                }
            )
            
            if was_created:
                created += 1
            else:
                skipped += 1
        
        return Response({
            'created': created,
            'skipped': skipped,
            'message': f'Successfully processed {created + skipped} readings'
        }, status=status.HTTP_201_CREATED)

