from datetime import date

from django.contrib.auth.models import User
from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse

from headerProfesional.models import Header
from objetivo.models import ObjetivoProfesional
from proyectos.models import Proyecto


# En tests no se ejecuta collectstatic, así que se usa el storage simple.
STORAGES_TEST = {
    'default': {'BACKEND': 'django.core.files.storage.FileSystemStorage'},
    'staticfiles': {'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage'},
}


@override_settings(STORAGES=STORAGES_TEST)
class OrdenCVTest(TestCase):
    """Orden esperado: objetivo 1 -> proyectos -> objetivo 2 -> certificaciones."""

    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user('tester', password='x12345678')
        Header.objects.create(usuario=self.user, nombre='Ana', primer_apellido='Pérez')
        ObjetivoProfesional.objects.create(usuario=self.user, titulo='OBJ-UNO', descripcion='a', orden=1)
        ObjetivoProfesional.objects.create(usuario=self.user, titulo='OBJ-DOS', descripcion='b', orden=2)
        Proyecto.objects.create(
            usuario=self.user, titulo='PROY-X', descripcion='d',
            fecha_inicio=date(2024, 1, 1), fecha_finalizacion=date(2024, 6, 1), estado='completado',
        )
        self.client.force_login(self.user)

    def assertEnOrden(self, texto, *marcas):
        posiciones = [texto.index(m) for m in marcas]
        self.assertEqual(posiciones, sorted(posiciones), f'Orden incorrecto: {marcas}')

    def test_home_orden(self):
        html = self.client.get(reverse('home')).content.decode()
        self.assertEnOrden(html, 'OBJ-UNO', 'PROY-X', 'OBJ-DOS', 'Certificaciones y Bootcamps')

    def test_html_exportado_orden_y_autocontenido(self):
        r = self.client.get(reverse('exportar_html'))
        self.assertIn('attachment', r['Content-Disposition'])
        html = r.content.decode()
        self.assertEnOrden(html, 'OBJ-UNO', 'PROY-X', 'OBJ-DOS', 'Certificaciones y Bootcamps')
        self.assertNotIn('/media/', html)

    def test_pdf_se_descarga(self):
        r = self.client.get(reverse('generar_pdf'))
        self.assertEqual(r['Content-Type'], 'application/pdf')
        self.assertTrue(r.content.startswith(b'%PDF'))

    def test_exportaciones_requieren_login(self):
        self.client.logout()
        for nombre in ('generar_pdf', 'exportar_html'):
            self.assertEqual(self.client.get(reverse(nombre)).status_code, 302)

    def test_cache_se_actualiza_al_editar(self):
        self.client.get(reverse('home'))
        Proyecto.objects.update(titulo='PROY-NUEVO')
        Proyecto.objects.first().save()  # dispara la señal que limpia la caché
        self.assertIn('PROY-NUEVO', self.client.get(reverse('home')).content.decode())


@override_settings(STORAGES=STORAGES_TEST)
class CVInglesTest(TestCase):
    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user('tester2', password='x12345678')
        Header.objects.create(usuario=self.user, nombre='Ana', primer_apellido='Pérez',
                              cargo_profesional='Desarrolladora', cargo_profesional_en='Developer')
        ObjetivoProfesional.objects.create(usuario=self.user, titulo='Formación', descripcion='uno',
                                           titulo_en='Education', descripcion_en='one', orden=1)
        ObjetivoProfesional.objects.create(usuario=self.user, titulo='Solo español', descripcion='dos', orden=2)
        self.client.force_login(self.user)

    def texto_pdf(self, nombre):
        from io import BytesIO
        from pypdf import PdfReader
        r = self.client.get(reverse(nombre))
        self.assertEqual(r.status_code, 200)
        return r, ''.join(p.extract_text() for p in PdfReader(BytesIO(r.content)).pages)

    def test_pdf_en_ingles(self):
        r, texto = self.texto_pdf('generar_pdf_en')
        self.assertIn('-en.pdf', r['Content-Disposition'])
        self.assertIn('Professional title', texto)
        self.assertIn('Developer', texto)
        self.assertIn('EDUCATION', texto)

    def test_ingles_usa_espanol_si_falta_traduccion(self):
        _, texto = self.texto_pdf('generar_pdf_en')
        self.assertIn('Solo español'.upper(), texto.upper())

    def test_pdf_espanol_no_cambia(self):
        _, texto = self.texto_pdf('generar_pdf')
        self.assertIn('Cargo profesional', texto)
        self.assertIn('FORMACIÓN', texto.upper())


class TraducirCVTest(TestCase):
    """El comando se prueba con un traductor simulado (no usa internet)."""

    class Falso:
        def translate(self, texto):
            return f'EN[{texto}]'

    def setUp(self):
        self.user = User.objects.create_user('trad', password='x12345678')
        Header.objects.create(usuario=self.user, cargo_profesional='Desarrollador')
        ObjetivoProfesional.objects.create(usuario=self.user, titulo='Formación Academica',
                                           descripcion='linea uno\n\nlinea dos', orden=1)
        ObjetivoProfesional.objects.create(usuario=self.user, titulo='Otro', descripcion='x',
                                           titulo_en='Mi título', orden=2)

    def ejecutar(self, *args):
        from io import StringIO
        from unittest import mock
        from django.core.management import call_command
        with mock.patch('home.management.commands.traducir_cv.Command.crear_traductor', return_value=self.Falso()):
            call_command('traducir_cv', *args, stdout=StringIO())

    def test_traduce_campos_vacios_conserva_lineas_y_glosario(self):
        self.ejecutar()
        o1, o2 = ObjetivoProfesional.objects.order_by('orden')
        self.assertEqual(o1.titulo_en, 'Education')                       # glosario
        self.assertEqual(o1.descripcion_en, 'EN[linea uno]\n\nEN[linea dos]')
        self.assertEqual(Header.objects.get().cargo_profesional_en, 'EN[Desarrollador]')
        self.assertEqual(o2.titulo_en, 'Mi título')                        # no pisa lo escrito

    def test_forzar_sobrescribe_y_dry_run_no_guarda(self):
        self.ejecutar('--dry-run')
        self.assertEqual(Header.objects.get().cargo_profesional_en, '')
        self.ejecutar('--forzar')
        self.assertEqual(ObjetivoProfesional.objects.get(orden=2).titulo_en, 'EN[Otro]')
