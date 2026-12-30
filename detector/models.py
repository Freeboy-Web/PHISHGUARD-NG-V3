from django.db import models


class ScanHistory(models.Model):

    SCAN_TYPES = (
        ("Email", "Email"),
        ("URL", "URL"),
    )

    scan_type = models.CharField(
        max_length=20,
        choices=SCAN_TYPES
    )

    input_data = models.TextField()

    prediction = models.CharField(
        max_length=50
    )

    confidence = models.FloatField()

    created_at = models.DateTimeField(
        auto_now_add=True
    )


    def __str__(self):
        return f"{self.scan_type} - {self.prediction}"