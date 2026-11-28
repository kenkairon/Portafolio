from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('exportar-html/', views.exportar_html, name='exportar_html'),
]
