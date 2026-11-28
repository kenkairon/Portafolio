from django import forms
from django.db.models import Q
from .models import Header
from .models import Habilidad
from iconos.models import Icono

class HeaderForm(forms.ModelForm):
    class Meta:
        model = Header
        exclude = ['usuario']
        widgets = {
            'nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nombre'}),
            'segundo_nombre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Segundo Nombre'}),
            'primer_apellido': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Apellido Paterno'}),
            'segundo_apellido': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Apellido Materno'}),
            'cargo_profesional': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Profesión o Cargo'}),
            'cargo_profesional_en': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Job title (optional, for the English CV)'}),
            'imagen': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Correo electrónico'}),
            'linkedin': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'Perfil de LinkedIn'}),
            'github': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'Perfil de GitHub'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Número de teléfono'}),
           
        }

class IconoSelect(forms.Select):
    """Select que agrega data-clase con la clase CSS, para la vista previa en JS."""
    def create_option(self, name, value, label, selected, index, subindex=None, attrs=None):
        option = super().create_option(name, value, label, selected, index, subindex, attrs)
        if value:
            try:
                icono = Icono.objects.get(pk=value.value)
                option["attrs"]["data-clase"] = icono.clase_css
            except Icono.DoesNotExist:
                pass
        return option


class HabilidadForm(forms.ModelForm):
    class Meta:
        model = Habilidad
        fields = ["nombre", "nivel", "icono"]
        widgets = {
            "nombre": forms.TextInput(attrs={"class": "form-control"}),
            "nivel": forms.Select(attrs={"class": "form-select"}),
            "icono": IconoSelect(attrs={"class": "form-select"}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)

        # Solo iconos marcados como favoritos por este usuario
        filtro = Q(iconofavorito__usuario=user) if user else Q(pk__in=[])

        # Si estamos editando y el icono actual ya no es favorito, igual se muestra
        if self.instance.pk and self.instance.icono_id:
            filtro |= Q(pk=self.instance.icono_id)

        self.fields["icono"].queryset = Icono.objects.filter(filtro).distinct().order_by("nombre")
        self.fields["icono"].empty_label = "Selecciona un icono favorito"