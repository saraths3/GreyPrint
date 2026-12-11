from django.db import models
from django.conf import settings
from django.utils import timezone
from django.core.validators import FileExtensionValidator
from uuid import uuid4

User = settings.AUTH_USER_MODEL

ALLOWED_EXTENSIONS = ('pdf', 'png', 'jpg', 'jpeg', 'webp')

def formatted_now() -> str:
    return timezone.localtime().strftime("%d-%m-%y/%H-%M-%S")

def document_file_path(instance, filename):
    user_part = getattr(instance.user, 'email', None) or str(instance.user.id)
    return f"documents/{formatted_now()}/{user_part}/{filename}"

class Document(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="documents",
    )
    file = models.FileField(
        upload_to=document_file_path,
        validators=[FileExtensionValidator(allowed_extensions=ALLOWED_EXTENSIONS)]
    )
    title = models.CharField(max_length=255, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if self.file and not self.title:
            self.title = self.file.name
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} - {self.uploaded_at}"