from django.db import models

class Prediction(models.Model):
    text = models.CharField(max_length=1000)
    label = models.CharField(max_length=4)
    confidence = models.FloatField()
    consistency = models.FloatField()
    text_weight = models.FloatField()
    image_weight = models.FloatField()
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-id"]
