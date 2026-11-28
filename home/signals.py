"""Vacía la caché de fragmentos cuando cambian los datos del CV.

Sin esto, los bloques `{% cache 600 ... %}` de home.html seguían mostrando
datos viejos hasta 10 minutos después de editar algo.
"""
from django.core.cache import cache
from django.db.models.signals import post_delete, post_save


def limpiar_cache(sender, **kwargs):
    cache.clear()


def conectar():
    from certificaciones.models import Certificacion
    from headerProfesional.models import Habilidad, Header
    from iconos.models import Icono
    from objetivo.models import ObjetivoProfesional
    from proyectos.models import Proyecto

    for modelo in (Header, Habilidad, Icono, ObjetivoProfesional, Proyecto, Certificacion):
        post_save.connect(limpiar_cache, sender=modelo, dispatch_uid=f'cv_cache_save_{modelo.__name__}')
        post_delete.connect(limpiar_cache, sender=modelo, dispatch_uid=f'cv_cache_del_{modelo.__name__}')
