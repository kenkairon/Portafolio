from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import render
from django.template.loader import render_to_string

from .cv import construir_contexto_cv, contexto_para_exportar


@login_required
def home(request):
    return render(request, 'home/home.html', construir_contexto_cv(request.user))


@login_required
def exportar_html(request):
    """Descarga el CV como un único index.html listo para subir a GitHub Pages."""
    html = render_to_string('home/cv_estatico.html', contexto_para_exportar(request.user))
    response = HttpResponse(html, content_type='text/html; charset=utf-8')
    response['Content-Disposition'] = 'attachment; filename="index.html"'
    return response

