"""Traduce al inglés los textos del CV (campos "(inglés)") usando deep-translator.

Uso:
    python manage.py traducir_cv                    # todos los usuarios, solo campos vacíos
    python manage.py traducir_cv --usuario kenkairon
    python manage.py traducir_cv --dry-run          # muestra qué haría, sin guardar
    python manage.py traducir_cv --forzar           # sobrescribe también lo ya escrito

Requiere internet (usa Google Translate) y:  pip install deep-translator
Las líneas que ya están en _glosario.py se traducen sin consultar a Google.
Revisa siempre el resultado antes de enviar el CV.
"""
import time

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand, CommandError

from certificaciones.models import Certificacion
from headerProfesional.models import Header
from objetivo.models import ObjetivoProfesional
from proyectos.models import Proyecto

from ._glosario import GLOSARIO  # traducciones ya revisadas: no consumen consultas a Google

# (modelo, campo origen -> campo inglés)
CAMPOS = [
    (Header, [('cargo_profesional', 'cargo_profesional_en')]),
    (ObjetivoProfesional, [('titulo', 'titulo_en'), ('descripcion', 'descripcion_en')]),
    (Proyecto, [('titulo', 'titulo_en'), ('descripcion', 'descripcion_en')]),
    (Certificacion, [('nombre', 'nombre_en')]),
]


class Command(BaseCommand):
    help = 'Traduce al inglés los campos "(inglés)" vacíos del CV con deep-translator.'

    def add_arguments(self, parser):
        parser.add_argument('--usuario', help='Nombre de usuario (por defecto, todos).')
        parser.add_argument('--forzar', action='store_true', help='Sobrescribe campos en inglés ya escritos.')
        parser.add_argument('--dry-run', action='store_true', help='Muestra los cambios sin guardarlos.')
        parser.add_argument('--pausa', type=float, default=1.0,
                            help='Segundos de espera entre consultas a Google (por defecto 1). Súbela si te bloquea.')

    def crear_traductor(self):
        try:
            from deep_translator import GoogleTranslator
        except ImportError:
            raise CommandError('Falta la librería. Instala con:  pip install deep-translator')
        return GoogleTranslator(source='es', target='en')

    def traducir_linea(self, traductor, linea, cache):
        limpia = linea.strip()
        if not limpia:
            return linea
        if limpia.lower() in GLOSARIO:
            return GLOSARIO[limpia.lower()]
        if limpia not in cache:
            cache[limpia] = self.pedir_traduccion(traductor, limpia)
        return cache[limpia]

    def pedir_traduccion(self, traductor, texto, reintentos=5):
        """Una consulta a Google con pausa previa y reintentos con espera creciente."""
        for intento in range(reintentos):
            time.sleep(self.pausa)  # Google permite ~5 consultas por segundo
            try:
                return traductor.translate(texto) or texto
            except Exception as e:
                if intento == reintentos - 1:
                    raise
                espera = 5 * (intento + 1)  # 5, 10, 15, 20 s
                self.stdout.write(f'  Google pidió esperar ({type(e).__name__}); reintento en {espera}s...')
                time.sleep(espera)

    def traducir_texto(self, traductor, texto, cache):
        """Traduce línea por línea para conservar listas y párrafos."""
        return '\n'.join(self.traducir_linea(traductor, l, cache) for l in texto.splitlines())

    def handle(self, *args, **opts):
        usuarios = User.objects.all()
        if opts['usuario']:
            usuarios = usuarios.filter(username=opts['usuario'])
            if not usuarios.exists():
                raise CommandError(f"No existe el usuario '{opts['usuario']}'.")

        self.pausa = opts['pausa']
        traductor = self.crear_traductor()
        cache, total = {}, 0

        for modelo, pares in CAMPOS:
            filtro = {'usuario__in': usuarios}
            for obj in modelo.objects.filter(**filtro):
                cambios = []
                for origen, destino in pares:
                    texto = getattr(obj, origen) or ''
                    if not texto.strip():
                        continue
                    if getattr(obj, destino) and not opts['forzar']:
                        continue
                    try:
                        nuevo = self.traducir_texto(traductor, texto, cache)
                    except Exception as e:  # red caída, límite de Google, etc.
                        raise CommandError(
                            f'No se pudo traducir ({e}). Lo ya traducido quedó guardado: '
                            'espera unos minutos y vuelve a ejecutar el comando (continúa donde quedó). '
                            'Si persiste, usa --pausa 2 o revisa tu conexión.')
                    setattr(obj, destino, nuevo)
                    cambios.append(destino)
                    self.stdout.write(f'{modelo.__name__} #{obj.pk} {destino}: {nuevo[:70]}')
                if cambios:
                    total += len(cambios)
                    if not opts['dry_run']:
                        # save() (y no update()) para que se limpie la caché del home
                        obj.save(update_fields=cambios)

        accion = 'Se traducirían' if opts['dry_run'] else 'Se tradujeron'
        self.stdout.write(self.style.SUCCESS(f'{accion} {total} campo(s). Revisa el PDF en inglés antes de enviarlo.'))
