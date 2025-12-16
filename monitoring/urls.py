from django.urls import path
from .views import DeviceListView, DeviceSummaryView, BulkReadingCreateView

urlpatterns = [
    path('devices/', DeviceListView.as_view(), name='device-list'),
    path('devices/<int:pk>/summary/', DeviceSummaryView.as_view(), name='device-summary'),
    path('readings/bulk/', BulkReadingCreateView.as_view(), name='bulk-readings'),
]

