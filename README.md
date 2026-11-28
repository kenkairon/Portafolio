# 🧠 cursoFinalDjango
**Educativo y de Aprendizaje Personal**

---

## 📌 Nombre del Proyecto
**Portafolio Profesional Online**

### 👤 Integrante
Carlos Vasquez

---

## 🎯 Objetivo General
Desarrollar una aplicación web que permita generar un currículum vitae en tiempo real, incorporando datos ingresados dinámicamente por el usuario y ofreciendo la opción de visualizar e imprimir el currículum finalizado.

---

## 📝 Descripción del Proyecto
El proyecto resuelve la dificultad que enfrentan muchas personas al crear, actualizar y presentar su currículum vitae. Al permitir ingresar datos en tiempo real y generar automáticamente un formato listo para impresión, facilita la creación de un CV profesional de manera rápida y accesible.

---

## ⚙️ Funcionalidad Principal
Permitir al usuario ingresar sus datos personales, académicos y laborales de forma estructurada, para luego generar automáticamente un currículum vitae que puede ser visualizado, descargado e impreso desde la plataforma.

---

## 👥 Usuarios del Sistema
Diseñado para personas que desean crear o actualizar su currículum de forma rápida y profesional. Incluye:
- Estudiantes 🎓
- Profesionales 👔
- Técnicos 🛠️

---

## 🔗 Repositorio en GitHub
[![GitHub](https://img.shields.io/badge/github-repo-blue?logo=github)](https://github.com/kenkairon/Portafolio.git)

---

## 🌐 URL del Proyecto en Producción
[🔗 Acceder a la Aplicación](https://portafolio-yyiq.onrender.com/)

---

## 🛠️ Tecnologías Utilizadas
- Django 5.1.5 🐍
- SQLite 🗄️
- Bootstrap 4.6 🎨
- Font Awesome 6.5.1 & Bootstrap Icons 1.11 🎯

---

## 🔄 Flujo del Sistema
📌 **Etapas:**
1. **Ingreso a la plataforma**
   - Registro o inicio de sesión 🔐
   - Acceso al dashboard principal

2. **Dashboard**
   - Header profesional
   - Habilidades 🧠
   - Objetivos 🎯
   - Proyectos 💼
   - Certificaciones 📜
   - Iconos 🎨

3. **Generación del CV**
   - Visualización en tiempo real 👀
   - Descarga e impresión 🖨️

---

## 🧬 Relación de los Modelos

### `headerProfesional`
- `Habilidad`: `ForeignKey(User)`
- `Habilidad`: `ForeignKey(Icono)`
- `Header`: `OneToOneField(User)`

### `Iconos`
- `Icono`: `ForeignKey(User)`

---

## ✅ Funcionalidades CRUD
- `Iconos`
- `headerProfesional` → `habilidades`
- `Objetivos`
- `Proyectos`
- `Certificaciones`

---

## ✉️ Servicio de Contacto
📬 Envío de correos a través de SMTP.  
Configurado en `settings.py` dentro del módulo `contacto`.

---

## 🛡️ Middleware
Implementado en el módulo `Accounts`.

Funciones:
- Protección: CSRF, HTTPS, Clickjacking 🔐
- Autenticación, sesiones y mensajes 🧾
- Redirección personalizada de usuarios 🔁

---

## 🧩 Fragment Caching
Usado en el módulo `home` para mejorar el rendimiento de carga de plantillas.

---

## ⚙️ GitHub Actions
Los tests se ejecutan automáticamente mediante CI/CD en GitHub Actions.  
📌 Resultado visible en la pestaña `Actions` del repositorio.

---

## 📄 Descargas del CV (PDF / HTML / Imprimir)
Desde el `home` (usuario con sesión iniciada):
- **Descargar CV (PDF)** → `certificaciones/certificaciones/pdf/`
- **Descargar HTML** → `home/exportar-html/` genera un único `index.html` con las imágenes incrustadas.
- **Imprimir** → usa el diálogo de impresión del navegador (oculta menú, footer y widget de WhatsApp).

Orden de secciones (web, PDF y HTML): Primer objetivo → Proyectos → Segundo objetivo (y siguientes) → Certificaciones.
El orden de los objetivos se define con el campo `orden` de cada objetivo.

### Publicar en GitHub Pages (manual)
1. Descarga el HTML y renómbralo/déjalo como `index.html`.
2. Súbelo a la raíz de un repositorio (por ejemplo `usuario.github.io`).
3. En el repo: *Settings → Pages → Deploy from a branch → main / (root)*.

### CV en inglés
Cada objetivo, proyecto, certificación y el header tienen un campo opcional **(inglés)**. El PDF en inglés usa esos campos y, si uno está vacío, el texto en español.
Para rellenarlos automáticamente (requiere internet, `pip install deep-translator`):
```
python manage.py traducir_cv --usuario TU_USUARIO --dry-run   # solo muestra
python manage.py traducir_cv --usuario TU_USUARIO             # guarda (no pisa lo ya escrito)
python manage.py traducir_cv --usuario TU_USUARIO --forzar    # sobrescribe todo
```
Revisa siempre el PDF en inglés después: la traducción automática puede fallar con términos técnicos.
