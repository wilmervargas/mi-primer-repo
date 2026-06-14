# dependencias/urls.py

from django.urls import path
from . import views

urlpatterns = [
    # CORRECCIÓN CLAVE: El listado debe estar en la cadena vacía
    # Esto coincide con /dependencias/
    path('', views.listado_dependencias, name='listado_dependencias'),
    path('crear/', views.crear_dependencias, name='crear_dependencias'), 
    path('editar/<int:id>/', views.editar_dependencias, name='editar_dependencias'),
    path('borrar/<int:id>/', views.borrar_dependencias, name='borrar_dependencias'),
    path('reporte/dependencias/pdf/', views.reporte_dependencias_pdf, name='reporte_dependencias_pdf'),
]   
