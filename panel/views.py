from django.shortcuts import render
from django.conf import settings


# Asegúrate de que el nombre sea exactamente 'panel' y en minúsculas
def panel(request):
    return render(request, 'panel/index.html')