from django.db import models

class Task(models.Model):
    title = models.CharField(max_length=255)
    due_date = models.DateField(null=True, blank=True)
    estimated_hours = models.FloatField(null=True, blank=True)
    importance = models.IntegerField(default=5)  # 1-10 scale
    dependencies = models.JSONField(default=list, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

class AlgorithmWeights(models.Model):
    urgency_weight = models.FloatField(default=0.35)
    importance_weight = models.FloatField(default=0.35)
    effort_weight = models.FloatField(default=0.15)
    dependency_weight = models.FloatField(default=0.15)

    def __str__(self):
        return f"Weights(U={self.urgency_weight}, I={self.importance_weight})"
