from django.db import models
from django.contrib.auth.models import User


class Categoria(models.Model):
    nombre = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.nombre


class Icono(models.Model):
    LIBRERIAS = [
        ('bootstrap', 'Bootstrap Icons'),
        ('fontawesome', 'Font Awesome'),
        ('otros', 'Otro'),
    ]
    # null = icono global (catálogo compartido)
    usuario = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    nombre = models.CharField(max_length=100)
    clase_css = models.CharField(max_length=100)
    libreria = models.CharField(max_length=50, choices=LIBRERIAS)
    categorias = models.ManyToManyField(Categoria, blank=True, related_name="iconos")  # NUEVO

    def __str__(self):
        return self.nombre

    class Meta:
        constraints = [
            # Un usuario no repite la misma clase
            models.UniqueConstraint(
                fields=["usuario", "clase_css"],
                name="unico_icono_por_usuario",
            ),
            # Entre los globales tampoco (NULL no cuenta como igual en un unique normal)
            models.UniqueConstraint(
                fields=["clase_css"],
                condition=models.Q(usuario__isnull=True),
                name="unico_icono_global",
            ),
        ]


class IconoFavorito(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    icono = models.ForeignKey(Icono, on_delete=models.CASCADE)

    class Meta:
        unique_together = ("usuario", "icono")