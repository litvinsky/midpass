from django.db import models


class StatusSnapshot(models.Model):
    uid = models.CharField(max_length=100)
    fetched_at = models.DateTimeField(auto_now_add=True)
    reception_date = models.DateField(null=True, blank=True)
    passport_status_id = models.IntegerField(null=True, blank=True)
    passport_status_name = models.CharField(max_length=200, blank=True)
    passport_status_color = models.CharField(max_length=50, blank=True)
    internal_status_name = models.CharField(max_length=200, blank=True)
    internal_status_percent = models.IntegerField(null=True, blank=True)
    raw_json = models.JSONField(default=dict)

    class Meta:
        ordering = ['-fetched_at']

    def __str__(self):
        return f"{self.uid} @ {self.fetched_at:%Y-%m-%d %H:%M}"
