from django.db import models

class MetricSample(models.Model):
    captured_at = models.DateTimeField(auto_now_add=True)
    cpu_percent = models.FloatField(default=0)
    memory_percent = models.FloatField(default=0)
    memory_used_mb = models.FloatField(default=0)
    memory_total_mb = models.FloatField(default=0)
    disk_percent = models.FloatField(default=0)
    disk_used_gb = models.FloatField(default=0)
    disk_total_gb = models.FloatField(default=0)
    uptime_seconds = models.FloatField(default=0)
    cpu_total_ticks = models.BigIntegerField(default=0)
    cpu_idle_ticks = models.BigIntegerField(default=0)

    class Meta:
        ordering = ["-captured_at"]
