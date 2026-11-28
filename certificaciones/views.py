from django.shortcuts import render, get_object_or_404, redirect
from .models import Certificacion
from .forms import CertificacionForm
from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.contrib.staticfiles import finders   
from django.template.loader import get_template
from django.http import HttpResponse
from xhtml2pdf import pisa
import os
from io import BytesIO
from django.core.paginator import Paginator
from django.utils import translation
from django.utils.text import slugify
from home.cv import construir_contexto_cv


@login_required
def certificacion_list(request):
    certificaciones_list = Certificacion.objects.filter(usuario=request.user)
    paginator = Paginator(certificaciones_list, 4)  

    page_number = request.GET.get('page')
    certificaciones = paginator.get_page(page_number)

    return render(request, 'certificaciones/certificacion_list.html', {'certificaciones': certificaciones})

@login_required
def certificacion_create(request):
    if request.method == 'POST':
        form = CertificacionForm(request.POST, request.FILES)
        if form.is_valid():
            certificacion = form.save(commit=False)
            certificacion.usuario = request.user
            certificacion.save()
            return redirect('certificacion_list')
    else:
        form = CertificacionForm()
    return render(request, 'certificaciones/certificacion_form.html', {'form': form})

@login_required
def certificacion_update(request, pk):
    certificacion = get_object_or_404(Certificacion, pk=pk, usuario=request.user)
    if request.method == 'POST':
        form = CertificacionForm(request.POST, request.FILES, instance=certificacion)
        if form.is_valid():
            form.save()
            return redirect('certificacion_list')
    else:
        form = CertificacionForm(instance=certificacion)
    return render(request, 'certificaciones/certificacion_form.html', {'form': form})

@login_required
def certificacion_delete(request, pk):
    certificacion = get_object_or_404(Certificacion, pk=pk, usuario=request.user)
    if request.method == 'POST':
        certificacion.delete()
        return redirect('certificacion_list')
    return render(request, 'certificaciones/certificacion_confirm_delete.html', {'certificacion': certificacion})



def link_callback(uri, rel):
    """Convierte /static/... en la ruta real del archivo para que xhtml2pdf pueda leerlo."""
    if uri.startswith(settings.STATIC_URL):
        ruta = uri[len(settings.STATIC_URL):]
        # desarrollo: carpeta static/ ; producción: staticfiles/ (collectstatic, con nombres con hash)
        for candidato in (finders.find(ruta), os.path.join(settings.STATIC_ROOT, ruta)):
            if candidato and os.path.isfile(candidato):
                return candidato
    return uri


def render_to_pdf(template_src, context_dict):
    template = get_template(template_src)
    html = template.render(context_dict)
    result = BytesIO()
    pdf = pisa.pisaDocument(BytesIO(html.encode("UTF-8")), result, encoding="UTF-8", link_callback=link_callback)
    if pdf.err:
        return None
    return HttpResponse(result.getvalue(), content_type='application/pdf')


ETIQUETAS_PDF = {
    'es': {
        'cargo': 'Cargo profesional', 'email': 'Email', 'telefono': 'Teléfono',
        'experiencia': 'Proyectos', 'sin_proyectos': 'Sin proyectos completados.',
        'desde': 'Desde', 'hasta': 'hasta', 'desde_solo': 'Desde',
        'certificaciones': 'Certificaciones', 'ver_cert': 'Ver certificación', 'ver_proyecto': 'Ver proyecto',
        'sin_certs': 'Sin certificaciones.',
    },
    'en': {
        'cargo': 'Professional title', 'email': 'Email', 'telefono': 'Phone',
        'experiencia': 'Work Experience and Projects', 'sin_proyectos': 'No completed projects.',
        'desde': 'From', 'hasta': 'to', 'desde_solo': 'Since',
        'certificaciones': 'Certifications', 'ver_cert': 'View certificate', 'ver_proyecto': 'View project',
        'sin_certs': 'No certifications.',
    },
}


def _texto(obj, campo, idioma):
    """Texto en el idioma pedido; si falta la versión en inglés, usa el español."""
    base = getattr(obj, campo)
    if idioma == 'en':
        return getattr(obj, f'{campo}_en', '') or base
    return base


def _preparar_idioma(contexto, idioma):
    header = contexto['header']
    if header:
        header.cargo_pdf = _texto(header, 'cargo_profesional', idioma)

    objetivos = ([contexto['primer_objetivo']] if contexto['primer_objetivo'] else []) + list(contexto['otros_objetivos'])
    for o in objetivos:
        o.titulo_pdf = _texto(o, 'titulo', idioma)
        o.descripcion_pdf = _texto(o, 'descripcion', idioma)

    contexto['proyectos'] = list(contexto['proyectos'])
    for p in contexto['proyectos']:
        p.titulo_pdf = _texto(p, 'titulo', idioma)
        p.descripcion_pdf = _texto(p, 'descripcion', idioma)

    contexto['certificaciones'] = list(contexto['certificaciones'])
    for c in contexto['certificaciones']:
        c.nombre_pdf = _texto(c, 'nombre', idioma)

    contexto['idioma'] = idioma
    contexto['etq'] = ETIQUETAS_PDF[idioma]
    return contexto


@login_required
def generar_pdf(request, idioma='es'):
    idioma = idioma if idioma in ETIQUETAS_PDF else 'es'
    contexto = _preparar_idioma(construir_contexto_cv(request.user), idioma)

    # translation.override hace que las fechas salgan en el idioma del CV (September 2023 / septiembre 2023)
    with translation.override(idioma):
        response = render_to_pdf('certificaciones/plantilla_pdf.html', contexto)
    if response is None:
        return HttpResponse('No se pudo generar el PDF.', status=500)

    header = contexto['header']
    base = f"cv-{header.nombre}-{header.primer_apellido}" if header else "cv"
    sufijo = '-en' if idioma == 'en' else ''
    response['Content-Disposition'] = f'attachment; filename="{slugify(base) or "cv"}{sufijo}.pdf"'
    return response

