from django import forms
from django.db.models import Q
from .models import ObjetivoProfesional
from iconos.models import Icono

class IconoSelect(forms.Select):
    """Select que agrega data-clase con la clase CSS, para vista previa en JS."""
    def create_option(self, name, value, label, selected, index, subindex=None, attrs=None):
        option = super().create_option(name, value, label, selected, index, subindex, attrs)
        if value:
            try:
                icono = Icono.objects.get(pk=value.value)
                option["attrs"]["data-clase"] = icono.clase_css
            except Icono.DoesNotExist:
                pass
        return option
    
class ObjetivoProfesionalForm(forms.ModelForm):
    class Meta:
        model = ObjetivoProfesional
        fields = ["titulo", "descripcion", "icono", "link", "modo_presentacion", "orden"]
        widgets = {
            "titulo": forms.TextInput(attrs={"class": "form-control"}),
            "descripcion": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
            "icono": IconoSelect(attrs={"class": "form-select"}),
            "link": forms.URLInput(attrs={"class": "form-control"}),
            "modo_presentacion": forms.Select(attrs={"class": "form-select"}),
            "orden": forms.NumberInput(attrs={"class": "form-control"}),
        }
class ObjetivoForm(forms.ModelForm):
    class Meta:
        model = ObjetivoProfesional
        fields = ['titulo', 'descripcion', 'icono', 'link', 'orden', 'modo_presentacion']
        widgets = {
            'titulo': forms.TextInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Título del objetivo'
            }),
            'descripcion': forms.Textarea(attrs={
                'class': 'form-control', 
                'rows': 4, 
                'placeholder': 'Descripción'
            }),
            'icono': forms.Select(attrs={'class': 'form-select'}),
            'link': forms.URLInput(attrs={
                'class': 'form-control', 
                'placeholder': 'URL opcional'
            }),
            'orden': forms.NumberInput(attrs={
                'class': 'form-control', 
                'placeholder': 'Número de orden'
            }),
            'modo_presentacion': forms.RadioSelect(attrs={'class': 'form-check-input'}),
        }
    
    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)

        # --- Icono: solo favoritos del usuario ---
        self.fields["icono"].required = False
        filtro = Q(iconofavorito__usuario=user) if user else Q(pk__in=[])
        if self.instance.pk and self.instance.icono_id:
            filtro |= Q(pk=self.instance.icono_id)
        self.fields["icono"].queryset = Icono.objects.filter(filtro).distinct().order_by("nombre")
        self.fields["icono"].empty_label = "Sin ícono / Selecciona un favorito"

        # --- Estilo de descripción según modo_presentacion ---
        modo = None
        if self.instance and self.instance.pk:
            modo = self.instance.modo_presentacion
        elif "modo_presentacion" in self.data:
            modo = self.data.get("modo_presentacion")
        elif "modo_presentacion" in self.initial:
            modo = self.initial.get("modo_presentacion")

        if modo == "parrafo":
            self.fields["descripcion"].widget.attrs["rows"] = 8
            self.fields["descripcion"].widget.attrs["style"] = "font-size: 1.1rem; line-height: 1.5;"

        # --- Líneas de descripción para el template ---
        if self.instance and self.instance.descripcion:
            self.descripcion_lineas = self.instance.descripcion.strip().split("\n")
        else:
            self.descripcion_lineas = []
