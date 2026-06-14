from django.shortcuts import render
from django.conf import settings


# Asegúrate de que el nombre sea exactamente 'panel' y en minúsculas
def home(request):
    return render(request, 'home/index.html')