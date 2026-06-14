from django.db import models
from django.utils import timezone

# =========================================================
# MODELO PRINCIPAL: PRODUCTO (Actualizado)
# =========================================================

class DependenciasDB(models.Model):
    # --- Identificación y Descripción ---
    cod_dependencia = models.CharField(max_length=20, unique=True, verbose_name='Código')
    descripcion = models.TextField(blank=True, null=True, verbose_name='Descripción Detallada')
    observaciones = models.TextField(blank=True, null=True, verbose_name='Observaciones') # Reposicionado aquí

    class Meta:
        verbose_name = 'DependenciasDB'
        verbose_name_plural = 'DependenciasDB'
        ordering = ['descripcion']
        
    def __str__(self):
        return f"{self.descripcion} ({self.cod_dependencia})"

