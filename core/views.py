from django.shortcuts import render, redirect, get_object_or_404
from .models import Document, ALLOWED_EXTENSIONS
from .forms import DocumentUploadForm, StaticDocumentUploadForm, ALLOWED_EXTENSIONS as ALLOWED_EXTENSIONS_STATIC
from django.contrib.auth.decorators import login_required
from django.conf import settings
from django.views.decorators.clickjacking import xframe_options_sameorigin





User = settings.AUTH_USER_MODEL

def home_view(request):
    return render(request, 'core/home.html')

@login_required(login_url='home')
def dashboard_view(request):
    context = {
        "total_pdfs":      124,
        "total_converted": 118,
        "total_failed":    6,
        "storage_used":    "45 MB",
        "recent_jobs":     [],
    }
    return render(request, "core/dashboard.html", context)



@login_required(login_url='home')
def files_view(request):
    form = DocumentUploadForm()
    if request.method == 'POST':
        if request.user.is_authenticated:
            form = DocumentUploadForm(request.POST, request.FILES)
            if form.is_valid():
                document = form.save(commit=False)
                document.user = request.user
                if not document.title and 'file' in request.FILES:
                    document.title = request.FILES['file'].name
                
                document.save()
                return redirect('files')
    documents = Document.objects.filter(user = request.user).order_by('-uploaded_at')
    context = {
        'form': form,
        'ALLOWED_EXTENSIONS': ALLOWED_EXTENSIONS,
    }
    if documents:
        context['documents'] = documents
    return render(request, 'core/files.html', context)

from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render


@login_required(login_url="home")
def document_update_view(request, pk):
    document = get_object_or_404(Document, pk=pk)
    if request.method == "POST":
        form = DocumentUploadForm(request.POST, request.FILES, instance=document)
        if form.is_valid():
            form.save()
            return redirect("files")
    else:
        form = DocumentUploadForm(instance=document)
    context = {
                "form": form,
                "document": document,
                "ALLOWED_EXTENSIONS": ["pdf", "png", "jpg", "jpeg"],
    }
    return render(
        request,
        "core/document_update.html",
        context,
        )

@login_required(login_url='home')
def document_delete_view(request, pk):
    document = get_object_or_404(Document, pk = pk, user = request.user)
    if request.method == 'POST':
        document.delete()
    return redirect('files')

@login_required(login_url='home')
def extract_links_view(request):
    form = StaticDocumentUploadForm()
    if request.method == 'POST':
        form = StaticDocumentUploadForm(request.POST, request.FILES)
        if form.is_valid():
            pass
    context = {
        'form': form,
        'ALLOWED_EXTENSIONS': ALLOWED_EXTENSIONS_STATIC,
        'links': []
    }
    return render(request, 'core/extract_links_static.html', context)