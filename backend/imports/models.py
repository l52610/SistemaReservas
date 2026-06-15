from django.db import models

class ImportBatch(models.Model):

    uploaded_by = models.ForeignKey("users.User", on_delete=models.CASCADE)

    created_at = models.DateTimeField(auto_now_add=True)

    file = models.FileField()

    status = models.CharField(max_length=20)


class ImportRow(models.Model):

    batch = models.ForeignKey(ImportBatch, on_delete=models.CASCADE)

    row_number = models.IntegerField()

    data = models.JSONField()

    error_message = models.TextField(blank=True)
