from django import forms
from .models import Proyecto

class ProyectoForm(forms.ModelForm):
    class Meta:
        model = Proyecto
        fields = ['titulo', 'descripcion', 'titulo_en', 'descripcion_en', 'enlace', 'fecha_inicio', 'fecha_finalizacion', 'estado']
        widgets = {
            'titulo_en': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Title (optional, for the English CV)'}),
            'descripcion_en': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'English description (optional)'}),
            'titulo': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ingrese el título del proyecto'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Descripción del proyecto'}),
            'enlace': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://github.com/usuario/proyecto (opcional)'}),
            'fecha_inicio': forms.DateInput(format='%Y-%m-%d', attrs={'class': 'form-control', 'type': 'date'}),
            'fecha_finalizacion': forms.DateInput(format='%Y-%m-%d', attrs={'class': 'form-control', 'type': 'date'}),
            'estado': forms.Select(attrs={'class': 'form-control'}),
        }