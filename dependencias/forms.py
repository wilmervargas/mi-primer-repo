from django import forms 
from django.forms import inlineformset_factory # NUEVA IMPORTACIÓN
from .models import DependenciasDB

# Asegúrate de importar Unidad también si la usas en el form
# Nota: La referencia a ArticuloBase se elimina ya que Producto ahora es el SKU.

# =================================================================
# Formulario para Crear/Editar un Producto (SKU/Variación)
# =================================================================

class VariacionDependenciaForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # self.fields['imagen'].required = False
        # Accede a la instancia del modelo si existe
        instance = getattr(self, 'instance', None)
        if instance and instance.cod_dependencia:
            # Si codigo tiene valor, hacer el campo readonly
            self.fields['cod_dependencia'].widget.attrs['readonly'] = 'readonly'
            self.fields['descripcion'].widget.attrs['autofocus'] = 'True'
        else:
            self.fields['cod_dependencia'].widget.attrs['autofocus'] = 'True'

    class Meta:
        model = DependenciasDB
        # CAMPOS MODIFICADOS: Se eliminan campos obsoletos y se usa el nuevo nombre
        fields = [
            'cod_dependencia', 'descripcion', 'observaciones'
        ]
        widgets = {
            'cod_dependencia': forms.TextInput(attrs={'style': 'color: black;', 'autofocus': 'autofocus'}),
            'descripcion': forms.Textarea(attrs={'rows': 3, 'style': 'color: black;'}),
            'observaciones': forms.Textarea(attrs={'rows': 3, 'style': 'color: black;'})
        }


    def clean_cod_dependencia(self):
        """Convierte el campo 'cod_dependencia' (SKU) a mayúsculas antes de guardar."""
        sku = self.cleaned_data.get('cod_dependencia')
        if sku:
            return sku.upper()
        return sku
    

# =================================================================
# Formulario para Filtrar el Listado de Inventario (Adaptado)
# =================================================================

class VariacionDependenciaFilterForm(forms.Form):
    search_query = forms.CharField(
        required=False,
        label='Buscar Codigo/Descrip. Dependencia', 
        widget=forms.TextInput(attrs={'class': 'form-control', 'style': 'color: black;', 'placeholder': 'escribe codigo/descripción'})
    )
    
