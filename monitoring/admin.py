from django.contrib import admin
from .models import Device, Reading


@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'location')
    search_fields = ('name', 'location')
    ordering = ('name',)


@admin.register(Reading)
class ReadingAdmin(admin.ModelAdmin):
    list_display = ('id', 'device', 'timestamp', 'power', 'status')
    list_filter = ('status', 'device')
    search_fields = ('device__name',)
    ordering = ('-timestamp',)
    date_hierarchy = 'timestamp'

