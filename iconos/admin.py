from django.contrib import admin
from .models import Categoria, Icono, IconoFavorito

admin.site.register(Categoria)
admin.site.register(IconoFavorito)


@admin.register(Icono)
class IconoAdmin(admin.ModelAdmin):
    list_display = ("nombre", "libreria", "usuario")
    list_filter = ("libreria", "categorias")
    search_fields = ("nombre", "clase_css")