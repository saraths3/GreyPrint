from django.urls import path
from .views import home_view, dashboard_view, files_view, document_update_view, document_delete_view, extract_links_view
urlpatterns = [
    path('', home_view, name='home'),
    path('dashboard/', dashboard_view, name='dashboard'),
    path('files/', files_view, name='files'),
    path('documents/<uuid:pk>/update/', document_update_view, name='document_update'),
    path('documents/<uuid:pk>/delete/', document_delete_view, name='document_delete'),
    path('extract_links/', extract_links_view, name='extract_links_static')
]