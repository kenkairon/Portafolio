# tu_app/management/commands/cargar_iconos.py
import json
import urllib.request

from django.core.management.base import BaseCommand
from django.db import transaction

from iconos.models import Icono  # ajusta el import

BOOTSTRAP_URL = "https://raw.githubusercontent.com/twbs/icons/main/font/bootstrap-icons.json"
FONTAWESOME_URL = "https://raw.githubusercontent.com/FortAwesome/Font-Awesome/6.x/metadata/icons.json"


def descargar_json(url):
    with urllib.request.urlopen(url, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


class Command(BaseCommand):
    help = "Carga el catálogo global de Bootstrap Icons y Font Awesome (free)"

    def handle(self, *args, **options):
        existentes = set(
            Icono.objects.filter(usuario__isnull=True).values_list("clase_css", flat=True)
        )
        nuevos = []

        self.stdout.write("Descargando Bootstrap Icons...")
        for nombre in descargar_json(BOOTSTRAP_URL).keys():
            clase = f"bi bi-{nombre}"
            if clase not in existentes:
                nuevos.append(Icono(nombre=nombre[:100], libreria="bootstrap", clase_css=clase))
                existentes.add(clase)

        self.stdout.write("Descargando Font Awesome...")
        for nombre, info in descargar_json(FONTAWESOME_URL).items():
            for estilo in info.get("free", []):
                clase = f"fa-{estilo} fa-{nombre}"
                if clase not in existentes:
                    nuevos.append(
                        Icono(
                            nombre=f"{nombre} ({estilo})"[:100],
                            libreria="fontawesome",
                            clase_css=clase,
                        )
                    )
                    existentes.add(clase)

        with transaction.atomic():
            Icono.objects.bulk_create(nuevos, batch_size=500)

        self.stdout.write(self.style.SUCCESS(f"Se crearon {len(nuevos)} iconos nuevos."))