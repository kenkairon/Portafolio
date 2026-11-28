"""Datos compartidos del CV.

Una sola fuente de verdad para que la página web, el PDF y el HTML exportado
muestren exactamente lo mismo y en el mismo orden:

    1. Primer objetivo
    2. Proyectos
    3. Segundo objetivo (y los siguientes, si existen)
    4. Certificaciones
"""
import base64
from io import BytesIO

from PIL import Image

from certificaciones.models import Certificacion
from headerProfesional.models import Habilidad, Header
from objetivo.models import ObjetivoProfesional
from proyectos.models import Proyecto


def construir_contexto_cv(usuario):
    objetivos = list(
        ObjetivoProfesional.objects.filter(usuario=usuario)
        .select_related('icono')
        .order_by('orden', 'id')
    )

    return {
        'header': Header.objects.filter(usuario=usuario).first(),

        # En el PDF, mostrar solamente las habilidades activas
        'habilidades': Habilidad.objects.filter(
            usuario=usuario,
            activa=True
        ).select_related('icono').order_by('nombre'),

        'primer_objetivo': objetivos[0] if objetivos else None,
        'otros_objetivos': objetivos[1:],

        'proyectos': Proyecto.objects.filter(
            usuario=usuario,
            estado='completado'
        ),

        'certificaciones': Certificacion.objects.filter(
            usuario=usuario
        ),
    }


def imagen_a_data_uri(campo, max_px=400):
    """Convierte un ImageField en un data URI (base64) reducido.

    Así el HTML exportado es un único archivo sin dependencias de /media/.
    Devuelve '' si no hay imagen o no se puede leer.
    """
    if not campo:
        return ''
    try:
        with campo.open('rb') as f:
            img = Image.open(f)
            img.load()
    except (OSError, ValueError):
        return ''

    img.thumbnail((max_px, max_px))
    buffer = BytesIO()
    if img.mode in ('RGBA', 'LA', 'P'):
        img.convert('RGBA').save(buffer, 'PNG', optimize=True)
        mime = 'image/png'
    else:
        img.convert('RGB').save(buffer, 'JPEG', quality=85, optimize=True)
        mime = 'image/jpeg'
    return f"data:{mime};base64,{base64.b64encode(buffer.getvalue()).decode()}"


def contexto_para_exportar(usuario):
    """Contexto del CV con las imágenes incrustadas en el propio HTML."""
    contexto = construir_contexto_cv(usuario)
    header = contexto['header']
    contexto['estatico'] = True
    contexto['foto_src'] = imagen_a_data_uri(header.imagen, 400) if header else ''
    contexto['certificaciones'] = [
        {
            'nombre': cert.nombre,
            'enlace': cert.enlace,
            'src': imagen_a_data_uri(cert.imagen, 300),
        }
        for cert in contexto['certificaciones']
    ]
    return contexto

