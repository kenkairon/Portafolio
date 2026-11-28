from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import IconoForm
from .models import Categoria, Icono, IconoFavorito


def _obtener_icono_editable(request, pk):
    """Staff puede tocar cualquiera; el resto solo los suyos (nunca los globales)."""
    if request.user.is_staff:
        return get_object_or_404(Icono, pk=pk)
    return get_object_or_404(Icono, pk=pk, usuario=request.user)


@login_required
def listar_iconos(request):
    # Globales (usuario nulo) + los propios del usuario
    iconos = Icono.objects.filter(
        Q(usuario__isnull=True) | Q(usuario=request.user)
    ).order_by("libreria", "nombre").distinct()

    q = request.GET.get("q", "").strip()
    libreria = request.GET.get("libreria", "")
    categoria = request.GET.get("categoria", "")
    solo_favoritos = request.GET.get("favoritos") == "1"

    if q:
        iconos = iconos.filter(nombre__icontains=q)
    if libreria:
        iconos = iconos.filter(libreria=libreria)
    if categoria:
        iconos = iconos.filter(categorias__id=categoria)
    if solo_favoritos:
        iconos = iconos.filter(iconofavorito__usuario=request.user)

    paginator = Paginator(iconos, 50)
    page_obj = paginator.get_page(request.GET.get("page"))

    favoritos_ids = set(
        IconoFavorito.objects.filter(usuario=request.user).values_list("icono_id", flat=True)
    )

    return render(request, "iconos/listar.html", {
        "page_obj": page_obj,
        "q": q,
        "libreria": libreria,
        "categoria": categoria,
        "solo_favoritos": solo_favoritos,
        "librerias": Icono.LIBRERIAS,
        "categorias": Categoria.objects.all(),
        "favoritos_ids": favoritos_ids,
    })


@login_required
@require_POST
def toggle_favorito(request, pk):
    icono = get_object_or_404(
        Icono, Q(usuario__isnull=True) | Q(usuario=request.user), pk=pk
    )
    fav, creado = IconoFavorito.objects.get_or_create(usuario=request.user, icono=icono)
    if not creado:
        fav.delete()
    return HttpResponseRedirect(request.META.get("HTTP_REFERER", "/"))


@login_required
def crear_icono(request):
    if request.method == "POST":
        form = IconoForm(request.POST)
        if form.is_valid():
            icono = form.save(commit=False)
            icono.usuario = request.user
            icono.save()
            messages.success(request, f'Ícono "{icono.nombre}" creado correctamente.')
            return redirect("listar_iconos")
    else:
        form = IconoForm()
    return render(request, "iconos/formulario.html", {"form": form})


@login_required
def editar_icono(request, pk):
    icono = _obtener_icono_editable(request, pk)
    if request.method == "POST":
        form = IconoForm(request.POST, instance=icono)
        if form.is_valid():
            form.save()
            messages.success(request, f'Ícono "{icono.nombre}" actualizado correctamente.')
            return redirect("listar_iconos")
    else:
        form = IconoForm(instance=icono)
    return render(request, "iconos/formulario.html", {"form": form})


@login_required
def eliminar_icono(request, pk):
    icono = _obtener_icono_editable(request, pk)
    if request.method == "POST":
        nombre = icono.nombre
        icono.delete()
        messages.success(request, f'Ícono "{nombre}" eliminado correctamente.')
        return redirect("listar_iconos")
    return render(request, "iconos/confirmar_eliminar.html", {"icono": icono})