from django import forms
from .models import Document
from django.core.validators import FileExtensionValidator

ALLOWED_EXTENSIONS = ('pdf', 'docx', 'txt', 'md', 'csv', 'xlsx')

class DocumentUploadForm(forms.ModelForm):

    class Meta:
        model = Document
        fields = ('title','file')

class StaticDocumentUploadForm(forms.Form):
    file = forms.FileField(
        validators=[FileExtensionValidator(allowed_extensions=ALLOWED_EXTENSIONS)]
        )