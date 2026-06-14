import os
# Configura el entorno de Django (necesario si ejecutas el script fuera de manage.py shell)
# os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'tu_proyecto.settings') 
# import django
# django.setup()

from .models import Categoria, Unidad, Almacen, Producto, InventarioAlmacen
from django.utils import timezone
from decimal import Decimal

def crear_datos_iniciales():
    print("--- Creando Datos Estáticos (Categorias, Unidades, Almacenes) ---")
    
    # 1. Categorías
    categorias_data = [
        {'cod': 'ELC', 'desc': 'Electrónica'},
        {'cod': 'HLG', 'desc': 'Hogar y Limpieza'},
        {'cod': 'RPA', 'desc': 'Ropa y Accesorios'},
    ]
    for data in categorias_data:
        Categoria.objects.update_or_create(
            cod_categoria=data['cod'], 
            defaults={'descripcion': data['desc']}
        )
    print(f"Categorías creadas: {Categoria.objects.count()}")

    # 2. Unidades
    unidades_data = [
        {'cod': 'UND', 'desc': 'Unidad'},
        {'cod': 'PAQ', 'desc': 'Paquete'},
        {'cod': 'KG', 'desc': 'Kilogramo'},
    ]
    for data in unidades_data:
        Unidad.objects.update_or_create(
            cod_unidad=data['cod'],
            defaults={'descripcion': data['desc']}
        )
    unidad_und = Unidad.objects.get(cod_unidad='UND')
    print(f"Unidades creadas: {Unidad.objects.count()}")

    # 3. Almacenes
    almacenes_data = [
        {'cod': 'A01', 'desc': 'Almacén Central', 'dir': 'Calle Principal 123'},
        {'cod': 'A02', 'desc': 'Almacén de Distribución', 'dir': 'Av. Secundaria 456'},
    ]
    for data in almacenes_data:
        Almacen.objects.update_or_create(
            cod_almacen=data['cod'],
            defaults={'descripcion': data['desc'], 'direccion': data['dir']}
        )
    almacen_a01 = Almacen.objects.get(cod_almacen='A01')
    almacen_a02 = Almacen.objects.get(cod_almacen='A02')
    print(f"Almacenes creados: {Almacen.objects.count()}")

    print("\n--- Creando Productos (SKUs) e Inventario ---")

    # Obtener FKs
    cat_elc = Categoria.objects.get(cod_categoria='ELC')
    cat_hlg = Categoria.objects.get(cod_categoria='HLG')
    
    # 4. Productos (SKUs)
    productos_data = [
        # Producto 1: Electrónica - Stock OK
        {
            'cod_producto': 'CEL-SAM-A1', 'desc': 'Smartphone Samsung Galaxy A1',
            'categoria': cat_elc, 'unidad': unidad_und,
            'costo': 150.00, 'precio': 250.00, 'stock_min': 5,
            'stock_a01': 15, 'stock_a02': 10
        },
        # Producto 2: Hogar - Stock Bajo
        {
            'cod_producto': 'JAB-LQD-05', 'desc': 'Jabón Líquido para Ropa 5L',
            'categoria': cat_hlg, 'unidad': Unidad.objects.get(cod_unidad='PAQ'),
            'costo': 8.50, 'precio': 12.50, 'stock_min': 10,
            'stock_a01': 3, 'stock_a02': 5
        },
        # Producto 3: Electrónica - Nuevo
        {
            'cod_producto': 'AUD-SOP-XL', 'desc': 'Audífonos Inalámbricos Supraaurales',
            'categoria': cat_elc, 'unidad': unidad_und,
            'costo': 40.00, 'precio': 65.00, 'stock_min': 8,
            'stock_a01': 20, 'stock_a02': 0
        },
    ]

    for item in productos_data:
        producto, created = Producto.objects.update_or_create(
            cod_producto=item['cod_producto'],
            defaults={
                'descripcion': item['desc'],
                'cod_categoria': item['categoria'],
                'cod_unidad': item['unidad'],
                'stock_minimo_global': item['stock_min'],
                'costo_compra': Decimal(item['costo']),
                'precio_venta': Decimal(item['precio']),
                'impuesto_aplicable': Decimal('0.15'), # Impuesto de ejemplo
                'activo': True,
                'fecha_alta': timezone.now()
            }
        )

        # 5. InventarioAlmacen (Stock por Almacén)
        InventarioAlmacen.objects.update_or_create(
            cod_producto=producto, cod_almacen=almacen_a01,
            defaults={'cantidad': item['stock_a01'], 'stock_minimo_almacen': item['stock_min']}
        )
        InventarioAlmacen.objects.update_or_create(
            cod_producto=producto, cod_almacen=almacen_a02,
            defaults={'cantidad': item['stock_a02'], 'stock_minimo_almacen': item['stock_min']}
        )
        
        accion = "creado" if created else "actualizado"
        print(f"-> Producto {producto.cod_producto} {accion} con stock total {item['stock_a01'] + item['stock_a02']}")


    print(f"\n¡Base de datos de Productos poblada exitosamente con {Producto.objects.count()} registros!")