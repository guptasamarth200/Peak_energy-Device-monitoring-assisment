from django.db import models
from django.core.validators import MinValueValidator


class Device(models.Model):
    name = models.CharField(max_length=100, unique=True)
    location = models.CharField(max_length=200, blank=True, null=True)
    
    def __str__(self):
        return self.name
    
    class Meta:
        ordering = ['name']


class Reading(models.Model):
    STATUS_CHOICES = [
        ('OK', 'OK'),
        ('OFFLINE', 'OFFLINE'),
        ('ERROR', 'ERROR'),
    ]
    
    device = models.ForeignKey(Device, on_delete=models.CASCADE, related_name='readings')
    timestamp = models.DateTimeField()
    power = models.FloatField(validators=[MinValueValidator(0.0)])
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    
    class Meta:
        unique_together = ('device', 'timestamp')
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['timestamp']),
            models.Index(fields=['device', 'timestamp']),
        ]
    
    def __str__(self):
        return f"{self.device.name} - {self.timestamp}"

