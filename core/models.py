from django.db import models
from django.conf import settings

User = settings.AUTH_USER_MODEL


class Document(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="documents",
    )
    file = models.FileField(upload_to="documents/%d-%m-%y/%H-%M-%S/")
    title = models.CharField(max_length=255, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if self.file and not self.title:
            self.title = self.file.name
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} - {self.uploaded_at}"