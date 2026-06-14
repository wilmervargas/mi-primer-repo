"""
URL configuration for core project.
"""
from django.contrib.auth import views as auth_views
from django.contrib import admin
from django.urls import path, include

# 1. IMPORTACIÓN MANDATORIA PARA MEDIAS
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('home.urls')),
    path('login/', include('login.urls')),
    path('panel/', include('panel.urls')),
    path('dependencias/', include('dependencias.urls')),
    path('manuales/', include('manuales.urls')),
    path('procedimientos/', include('procedimientos.urls')),  # NUEVA LÍNEA PARA PROCEDIMIENTOS
    path('formularios/', include('formularios.urls')),  # NUEVA LÍNEA PARA FORMULARIOS
    path('protocolos/', include('protocolos.urls')),  # NUEVA LÍNEA PARA FORMULARIOS
    path('baselegal/', include('baselegal.urls')),  # NUEVA LÍNEA PARA FORMULARIOS
]

# 2. ACTIVACIÓN DE SERVIDOR DE MEDIAS EN DESARROLLO
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)