
import os
import logging
from datetime import datetime
from io import BytesIO
from xhtml2pdf import pisa

from django.shortcuts import render, redirect, get_object_or_404
from django.template.loader import get_template
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator, EmptyPage
from django.conf import settings
from django.contrib.staticfiles import finders
from django.http import Http404, HttpResponse
from django.urls import reverse
from django.db.models import Q
from django.db import IntegrityError
from django.db.models.deletion import ProtectedError

# SEGURIDAD E HISTÓRICO DE LOS REGISTROS (AUDITORÍA)
from django.contrib.contenttypes.models import ContentType
from django.contrib.admin.models import LogEntry, ADDITION, CHANGE, DELETION

# IMPORTACIÓN DE MODELOS Y FORMULARIOS PROPIOS DEL MÓDULO
from .models import DependenciasDB
from .forms import VariacionDependenciaForm, VariacionDependenciaFilterForm

logger = logging.getLogger(__name__)

# =================================================================
# VISTA PRINCIPAL DE DEPENDENCIAS CON FILTROS Y ORDENACIÓN
# =================================================================
@login_required
def listado_dependencias(request):
    filter_form = VariacionDependenciaFilterForm(request.GET)
    queryset_dependencias = DependenciasDB.objects.all()

    # =========================================================
    # 📌 PERSISTENCIA TOTAL: Captura filtros, orden Y página
    # =========================================================
    
    # 1. Parámetros actuales completos (Para botones Editar/Borrar)
    full_query_params = request.GET.copy()
    query_string_with_page = full_query_params.urlencode()
    
    # 2. Parámetros para el PAGINADOR (Sin la variable 'page')
    paginator_params = full_query_params.copy()
    if 'page' in paginator_params:
        del paginator_params['page']
    query_string_for_paginator = paginator_params.urlencode()

    # 3. Parámetros limpios (Sin 'page' ni 'order_by') para los headers de la tabla
    clean_params = paginator_params.copy()
    if 'order_by' in clean_params:
        del clean_params['order_by']
    clean_query_string = clean_params.urlencode()

    # =========================================================

    # Procesamiento de Filtros del Formulario
    if filter_form.is_valid():
        data = filter_form.cleaned_data
        
        # Filtro de Búsqueda por Código de Dependencia o Descripción
        search_query = data.get('search_query')
        if search_query:
            queryset_dependencias = queryset_dependencias.filter(
                Q(cod_dependencia__icontains=search_query) | 
                Q(descripcion__icontains=search_query)
            )

    # Ordenación (Por defecto ordena por descripción tal como dicta el Meta del Modelo)
    order_by_principal = request.GET.get('order_by', 'cod_dependencia') 
    campos_ordenar = [order_by_principal]
    
    # Asegura orden secundario de consistencia
    if order_by_principal.lstrip('-') != 'cod_dependencia':
        campos_ordenar.append('cod_dependencia')

    lista_dependencias = queryset_dependencias.order_by(*campos_ordenar) 

    # Paginación (Fija en 50 registros por página - nota: en tu código tenías 5, mantengo lógica del Paginator)
    page_number = request.GET.get('page', 1)
    paginator = Paginator(lista_dependencias, 50)  # Modifica aquí a 50 si deseas restaurar el volumen por página
    try:
        page_obj = paginator.page(page_number)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)
    except Exception:
        raise Http404('*** Página no encontrada ***')

    # Contexto para el HTML (listado.html)
    datos = {
        'titulo': 'Tabla Maestro de Dependencias',
        'subpagina': 'subpage',
        'entity': page_obj, 
        'paginator': paginator,
        'order_by': order_by_principal,
        'filter_form': filter_form,
        
        # Variables de persistencia de URLs
        'query_string': query_string_for_paginator,  
        'full_query_string': query_string_with_page, 
        'clean_query_string': clean_query_string,
        
        # AJUSTE: Pasamos los parámetros completos para que los formularios de acción sepan a dónde regresar
        'retorno_url': query_string_with_page,    
    }
    return render(request, 'dependencias/listado.html', datos)


# =================================================================
# VISTAS CRUD (Crear, Editar, Borrar) - Redirección con QueryString
# =================================================================
@login_required
def crear_dependencias(request):
    formulario = VariacionDependenciaForm(request.POST or None, request.FILES or None)
    
    # AJUSTE: Captura siempre la query string completa (con página incluida)
    full_query_string = request.POST.get('query_string', request.GET.get('query_string', '')) 
    
    datos = {
        'titulo': 'Tabla Maestro de Dependencias', 
        'subpagina': 'subpage', 
        'formulario': formulario,
        'query_string': full_query_string, 
    }
    
    if request.method == 'POST' and formulario.is_valid(): 
        try:
            dependencia = formulario.save() 
            
            LogEntry.objects.create(
                user_id=request.user.pk,
                content_type_id=ContentType.objects.get_for_model(dependencia).pk,
                object_id=dependencia.pk,
                object_repr=str(dependencia),
                action_flag=ADDITION,
                change_message=f'Dependencia {dependencia.cod_dependencia} creada mediante vista personalizada.'
            )
            
            messages.success(request, 'Dependencia creada exitosamente', extra_tags='procesado ✅')
            
            base_url = reverse('listado_dependencias')
            redirect_url = f'{base_url}?{full_query_string}' if full_query_string else base_url
            return redirect(redirect_url)
    
        except (OverflowError, IntegrityError, Exception) as e:
            logger.error(f"Fallo crítico al crear dependencia para usuario {request.user.pk}: {e}", exc_info=True)
            LogEntry.objects.create(
                user_id=request.user.pk,
                content_type_id=ContentType.objects.get_for_model(DependenciasDB).pk, 
                object_id=None,
                object_repr='Fallo en la creación de Dependencia', 
                action_flag=4,
                change_message=f'ERROR CRÍTICO: No se pudo crear la dependencia. Causa: {type(e).__name__}.'
            )
            messages.error(request, 'Error grave de ejecución. La dependencia NO fue creada. Por favor, contacte a soporte.', extra_tags='error ❌')

    return render(request, 'dependencias/crear.html', datos)


#------------------------------------------
@login_required
def editar_dependencias(request, id):
    dependencia = get_object_or_404(DependenciasDB, id=id) 
    
    if request.method == 'POST':
        full_query_string = request.POST.get('query_string', '')
    else:
        # AJUSTE: Mantiene los parámetros completos tal cual ingresaron del listado
        full_query_string = request.GET.urlencode()

    formulario = VariacionDependenciaForm(request.POST or None, request.FILES or None, instance=dependencia)

    datos = {
        'titulo': 'Tabla Maestro de Dependencias', 
        'subpagina': 'subpage', 
        'formulario': formulario, 
        'query_string': full_query_string,
    }
    
    if request.method == 'POST' and formulario.is_valid():
        try:
            campos_modificados = formulario.changed_data 
            dependencia = formulario.save() 
            
            if campos_modificados:
                change_message = 'Campos modificados: ' + ', '.join(campos_modificados)
            else:
                change_message = 'Guardado sin cambios detectados.'

            LogEntry.objects.create(
                user_id=request.user.pk,
                content_type_id=ContentType.objects.get_for_model(dependencia).pk,
                object_id=dependencia.pk,
                object_repr=str(dependencia),
                action_flag=CHANGE, 
                change_message=f'Dependencia {dependencia.cod_dependencia} editada. Detalle: {change_message}'
            )

            messages.success(request, f'Dependencia {dependencia.cod_dependencia} editada exitosamente', extra_tags='procesado ✅')
            
            base_url = reverse('listado_dependencias')
            if full_query_string:
                return redirect(f'{base_url}?{full_query_string}')
            return redirect('listado_dependencias')

        except (IntegrityError, Exception) as e:
            logger.error(f"Fallo crítico al editar dependencia ID {id}: {e}", exc_info=True)
            LogEntry.objects.create(
                user_id=request.user.pk,
                content_type_id=ContentType.objects.get_for_model(dependencia).pk, 
                object_id=dependencia.pk,
                object_repr=f'Error en Dependencia {dependencia.cod_dependencia}',
                action_flag=4,
                change_message=f'ERROR CRÍTICO: No se pudo guardar la edición. Causa: {type(e).__name__}.'
            )
            messages.error(request, 'Error grave de ejecución. Los cambios NO fueron guardados.', extra_tags='error ❌')

    return render(request, 'dependencias/editar.html', datos)


#------------------------------------------
@login_required
def borrar_dependencias(request, id):
    dependencia = get_object_or_404(DependenciasDB, id=id) 
    sku_dependencia = dependencia.cod_dependencia 
    
    query_string = request.POST.get('query_string', request.GET.urlencode())

    try:
        dependencia.delete()
        
        LogEntry.objects.create(
            user_id=request.user.pk,
            content_type_id=ContentType.objects.get_for_model(DependenciasDB).pk,
            object_id=id, 
            object_repr=f"{sku_dependencia} (Borrado)",
            action_flag=DELETION,
            change_message=f'Dependencia {sku_dependencia} eliminada mediante vista personalizada.'
        )
        messages.success(request, f'Dependencia {sku_dependencia} fue borrada exitosamente', extra_tags='procesado ✅')
        
    except ProtectedError as e:
        logger.error(f"Intento fallido de borrar Dependencia {sku_dependencia} por ProtectedError: {e}")       
        
        if e.args and isinstance(e.args[1], set) and e.args[1]:
            referencing_model = next(iter(e.args[1])).__class__.__name__
            msg = (
                f"ERROR: No se puede eliminar la dependencia {sku_dependencia}. "
                f"Está enlazada a registros activos en el módulo o modelo de **'{referencing_model}'**."
            )
        else:
            msg = f"ERROR: No se puede eliminar la dependencia {sku_dependencia} because está siendo referenciada en el sistema."

        messages.error(request, msg, extra_tags='error ❌')
        
    base_url = reverse('listado_dependencias') 
    if query_string:
        return redirect(f'{base_url}?{query_string}')
    return redirect('listado_dependencias')


# ---------------------------------------------------------------------------------
# REPORTE PDF
# ---------------------------------------------------------------------------------
@login_required
def reporte_dependencias_pdf(request):
    search_query = request.GET.get('search_query')
    order_by = request.GET.get('order_by', 'descripcion')

    queryset = DependenciasDB.objects.all()
    if search_query:
        queryset = queryset.filter(
            Q(cod_dependencia__icontains=search_query) | Q(descripcion__icontains=search_query)
        )

    dependencias = queryset.order_by(order_by)

    def link_callback(uri, rel):
        if uri.startswith(settings.STATIC_URL):
            path = uri.replace(settings.STATIC_URL, "")
            result = finders.find(path)
            if result:
                return result
        return uri

    context = {
        'dependencias': dependencias,
        'titulo_reporte': 'Reporte de Dependencias',
        'logo_path': f"{settings.STATIC_URL}img/membrete.png",
        'fecha_emision': datetime.now(),
    }
    
    template = get_template('reportes/reporte_dependencias_pdf.html')
    html = template.render(context)
    result = BytesIO()
    
    pisa_status = pisa.CreatePDF(html, dest=result, encoding='utf-8', link_callback=link_callback)
    if pisa_status.err: 
        return HttpResponse('Error al generar el PDF', status=500)
        
    response = HttpResponse(result.getvalue(), content_type='application/pdf')
    response['Content-Disposition'] = 'inline; filename="Reporte_Dependencias.pdf"'
    return response