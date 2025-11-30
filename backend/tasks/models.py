from django.db import models


class Task(models.Model):
    title = models.CharField(max_length=255)
    due_date = models.DateField(null=True, blank=True)
    estimated_hours = models.FloatField(null=True, blank=True)
    importance = models.IntegerField(null=True, blank=True)  # 1-10
    # store dependency ids as comma-separated list for simplicity
    dependencies = models.JSONField(default=list, blank=True)

    def __str__(self) -> str:
        return self.title

