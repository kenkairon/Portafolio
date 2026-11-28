from django.core.management.base import BaseCommand
from django.db.models import Q

from iconos.models import Categoria, Icono

CATEGORIAS = {
    "Currículum": [
        "person", "user", "id-card", "file-text", "file-earmark-person", "file-lines",
        "mortarboard", "graduation", "award", "certificate", "book", "envelope",
        "telephone", "phone", "geo-alt", "location", "linkedin", "translate",
        "trophy", "calendar", "clipboard",
    ],
    "Proyectos": [
        "folder", "kanban", "diagram", "list-check", "clipboard-check", "puzzle",
        "rocket", "lightbulb", "gear", "tools", "wrench", "github", "git",
        "layers", "box", "bar-chart", "graph",
    ],
    "Desarrollo web": [
        "code", "terminal", "html5", "css3", "js", "python", "react", "node",
        "database", "server", "cloud", "globe", "browser", "window", "laptop",
        "bug", "cpu", "braces", "api", "docker", "php", "java",
    ],
    "Búsqueda de trabajo": [
        "briefcase", "building", "search", "send", "envelope-paper", "handshake",
        "people", "chat", "megaphone", "bullseye", "suitcase",
        "cash", "currency", "clock", "bookmark", "check-circle",
    ],
}


class Command(BaseCommand):
    help = "Asigna categorías a los iconos globales según palabras clave"

    def handle(self, *args, **options):
        for nombre_cat, palabras in CATEGORIAS.items():
            categoria, _ = Categoria.objects.get_or_create(nombre=nombre_cat)
            filtro = Q()
            for palabra in palabras:
                filtro |= Q(nombre__icontains=palabra)
            iconos = Icono.objects.filter(usuario__isnull=True).filter(filtro)
            categoria.iconos.add(*iconos)
            self.stdout.write(f"{nombre_cat}: {iconos.count()} iconos")