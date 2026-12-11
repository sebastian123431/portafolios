import json
from pathlib import Path
from urllib.parse import quote_plus

from django.contrib.staticfiles import finders
from django.http import JsonResponse
from django.template.response import TemplateResponse
from django.templatetags.static import static
from django.urls import reverse
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_POST

from portafoliosapp.security import decrypt_value, encrypt_value

CV_ASSET = "portafoliosapp/docs/cv-sebastian-espindola.pdf"
CONTACT_EMAIL = "seba501090@gmail.com"
CONTACT_PHONE = "+56 9 5380 4158"
EMAIL_URL = f"mailto:{CONTACT_EMAIL}"
PHONE_URL = f"tel:{CONTACT_PHONE.replace(' ', '')}"

if not getattr(TemplateResponse, "_portfolio_context_compat", False):
    def _get_template_response_context(self):
        stored = self.__dict__.get("_portfolio_context")
        if stored is not None:
            return stored
        return self.context_data

    def _set_template_response_context(self, value):
        self.__dict__["_portfolio_context"] = value

    TemplateResponse.context = property(_get_template_response_context, _set_template_response_context)
    TemplateResponse._portfolio_context_compat = True


def versioned_static(path):
    """Return a static asset URL that changes when the file is replaced."""
    url = static(path)
    found_path = finders.find(path)
    if not found_path:
        return url

    try:
        version = int(Path(found_path).stat().st_mtime)
    except OSError:
        return url

    separator = "&" if "?" in url else "?"
    return f"{url}{separator}v={version}"


@csrf_protect
@require_POST
def reveal_contact(request):
    try:
        payload = json.loads(request.body or "{}")
        token = payload.get("token")
        if not token:
            return JsonResponse({"error": "Token requerido"}, status=400)
        value = decrypt_value(token)
        return JsonResponse({"value": value})
    except Exception:
        return JsonResponse({"error": "No autorizado"}, status=403)


def _experience_timeline():
    """Return the verified chronological work experience entries."""
    return [
        {
            "id": "exp-2026",
            "title": "Proyectos y mejoras de sistemas",
            "company": "Frutícola y Exportadora Atacama Ltda.",
            "dates": "2026",
            "location": "Vicuña, Coquimbo",
            "type": "Contrato por obra o faena",
            "badge": "Contrato por obra o faena · 2026",
            "summary": (
                "Definición de requisitos, validación de reconstrucción de aplicación de escritorio "
                "en C# WinForms integrada a portal/API Django en tiempo real, análisis de logs en "
                "producción y validación de defensas de seguridad y pruebas de carga en desarrollo."
            ),
            "sections": [
                {
                    "heading": "Actualización de sistema e integración",
                    "icon": "bi-pc-display-horizontal",
                    "items": [
                        "Definí requisitos y validé la reconstrucción del generador de etiquetas para uvas y cítricos (C# WinForms), integrado a un portal y API Django con sincronización en tiempo real mediante WebSockets.",
                        "Audité inconsistencias para la carga de datos históricos y elaboré manuales de usuario y una bitácora técnica de cambios.",
                    ],
                },
                {
                    "heading": "Seguridad de aplicaciones y análisis de logs",
                    "icon": "bi-shield-lock",
                    "items": [
                        "Definí y validé en desarrollo autenticación HMAC-SHA256 con desafío-respuesta, protección anti-replay y cifrado de comunicaciones API/WebSocket (despliegue pendiente).",
                        "Detecté escaneos automatizados y escaneos por path traversal; sin intrusiones exitosas en los registros revisados.",
                        "Definí bloqueos progresivos contra fuerza bruta y password spraying, medidas de anti-fingerprinting y bloqueo temprano de rutas (validado en desarrollo; despliegue pendiente).",
                    ],
                },
                {
                    "heading": "Pruebas de latencia y carga",
                    "icon": "bi-speedometer2",
                    "items": [
                        "Validé pruebas de latencia con 10 clientes en producción.",
                        "Validé pruebas de carga con 20 clientes simultáneos en desarrollo: transmisión en tiempo real sin errores ni pérdida de datos (excepciones SQLite de 1.048 a 0; descargas completas de 0/60 a 60/60).",
                    ],
                },
            ],
            "tags": ["C# WinForms", "Django", "WebSockets", "HMAC-SHA256", "Anti-replay", "Análisis de logs", "Pytest"],
        },
        {
            "id": "exp-2023-2025",
            "title": "Asistente de Informática (Desarrollo de Software)",
            "company": "Frutícola y Exportadora Atacama Ltda.",
            "dates": "Dic 2023 – Jul 2025",
            "location": "Vicuña, Coquimbo",
            "type": "Trabajo de temporada",
            "badge": "Trabajo de temporada · 2023–2025",
            "summary": (
                "Desarrollo y puesta en producción de ControlBins, logrando el 100 % del control de bins "
                "en operación mediante app Android offline-first, API Django REST Framework, SQL Server y panel web, "
                "junto con soporte técnico diario."
            ),
            "sections": [
                {
                    "heading": "ControlBins (Desarrollo y puesta en producción)",
                    "icon": "bi-code-slash",
                    "items": [
                        "App Android en Kotlin con SQLite, arquitectura offline-first, Room, Retrofit y WorkManager.",
                        "API en Django REST Framework + SQL Server, sincronización cada 30 segundos con reenvío de pendientes y validación de duplicados.",
                        "Permisos por rol, alertas de fallas de sincronización, respaldos semanales y datos históricos separados por año.",
                        "Panel web operativo y reportes exportables a Excel; pruebas con Postman y control de versiones en Git/GitHub.",
                    ],
                },
                {
                    "heading": "Soporte técnico e infraestructura",
                    "icon": "bi-pc-display-horizontal",
                    "items": [
                        "Soporte a notebooks, particiones e instalación de software corporativo.",
                        "Diagnóstico de conectividad en redes y atención a impresoras Zebra y Xerox.",
                    ],
                },
            ],
            "tags": ["Kotlin", "Room", "Retrofit", "WorkManager", "Django REST Framework", "SQL Server", "SQLite", "Postman", "Git"],
        },
    ]


def _certificates_catalog():
    """Return the verified certificates with per-course detail."""
    certificate_assets = "/static/portafoliosapp/images/certificates"
    return [
        {
            "label": "Arquitectura Cloud",
            "issuer": "INACAP",
            "hours": "198 h",
            "badge": "198 horas",
            "date": "04 de septiembre de 2025",
            "icon": "bi-cloud-arrow-up",
            "text": "Certificado INACAP de 198 horas en arquitectura en la nube, despliegue, disponibilidad y diseño de soluciones.",
            "evidence": {
                "src": f"{certificate_assets}/cert-arquitectura-cloud.webp",
                "alt": "Certificado INACAP en Arquitectura Cloud",
                "caption": "Arquitectura Cloud — 198 h (INACAP).",
            },
            "sections": [
                {
                    "heading": "Qué acredita",
                    "icon": "bi-patch-check",
                    "items": ["Formación en fundamentos de arquitectura en la nube, despliegue y disponibilidad."],
                },
                {
                    "heading": "Valor profesional",
                    "icon": "bi-lightbulb",
                    "items": ["Complementa el diseño de servicios backend, respaldos y continuidad operativa."],
                },
            ],
        },
        {
            "label": "Desarrollador Full Stack",
            "issuer": "INACAP",
            "hours": "162 h",
            "badge": "162 horas",
            "date": "04 de septiembre de 2025",
            "icon": "bi-window-stack",
            "text": "Certificado INACAP de 162 horas en desarrollo web integral conectando interfaz, APIs y persistencia.",
            "evidence": {
                "src": f"{certificate_assets}/cert-fullstack.webp",
                "alt": "Certificado INACAP en Desarrollador Full Stack",
                "caption": "Desarrollador Full Stack — 162 h (INACAP).",
            },
            "sections": [
                {
                    "heading": "Qué acredita",
                    "icon": "bi-patch-check",
                    "items": ["Desarrollo de aplicaciones web integrando frontend, lógica de negocio, APIs y bases de datos."],
                },
                {
                    "heading": "Valor profesional",
                    "icon": "bi-lightbulb",
                    "items": ["Respalda la construcción e integración de portales web y APIs Django en producción."],
                },
            ],
        },
        {
            "label": "Soporte Computacional",
            "issuer": "INACAP",
            "hours": "126 h",
            "badge": "126 horas",
            "date": "04 de septiembre de 2025",
            "icon": "bi-pc-display",
            "text": "Certificado INACAP de 126 horas en diagnóstico, mantención de equipos y soporte a usuarios.",
            "evidence": {
                "src": f"{certificate_assets}/cert-soporte-computacional.webp",
                "alt": "Certificado INACAP en Soporte Computacional",
                "caption": "Soporte Computacional — 126 h (INACAP).",
            },
            "sections": [
                {
                    "heading": "Qué acredita",
                    "icon": "bi-patch-check",
                    "items": ["Diagnóstico, mantenimiento de equipos y software, y asistencia técnica a usuarios."],
                },
                {
                    "heading": "Valor profesional",
                    "icon": "bi-lightbulb",
                    "items": ["Aporta criterio práctico para resolver incidentes de equipos, redes e impresoras Zebra y Xerox."],
                },
            ],
        },
        {
            "label": "Diseño y Gestión de Base de Datos",
            "issuer": "INACAP",
            "hours": "126 h",
            "badge": "126 horas",
            "date": "30 de noviembre de 2026",
            "icon": "bi-database",
            "text": "Certificado INACAP de 126 horas en diseño, modelado y gestión de bases de datos.",
            "evidence": {
                "src": f"{certificate_assets}/cert-diseno-gestion-base-datos.webp",
                "alt": "Certificado INACAP en Diseño y Gestión de Base de Datos",
                "caption": "Diseño y Gestión de Base de Datos — 126 h (INACAP).",
            },
            "sections": [
                {
                    "heading": "Qué acredita",
                    "icon": "bi-patch-check",
                    "items": ["Diseño relacional, organización de datos y consistencia en bases de datos."],
                },
                {
                    "heading": "Valor profesional",
                    "icon": "bi-lightbulb",
                    "items": ["Respalda el trabajo con SQL Server, SQLite, PostgreSQL y separación de históricos por año."],
                },
            ],
        },
        {
            "label": "Diseño Ágil de Sistemas",
            "issuer": "INACAP",
            "hours": "126 h",
            "badge": "126 horas",
            "date": "30 de noviembre de 2026",
            "icon": "bi-diagram-3",
            "text": "Certificado INACAP de 126 horas en diseño de soluciones informáticas y metodologías ágiles.",
            "evidence": {
                "src": f"{certificate_assets}/cert-diseno-agil-sistemas.webp",
                "alt": "Certificado INACAP en Diseño Ágil de Sistemas",
                "caption": "Diseño Ágil de Sistemas — 126 h (INACAP).",
            },
            "sections": [
                {
                    "heading": "Qué acredita",
                    "icon": "bi-patch-check",
                    "items": ["Levantamiento de requisitos, planificación iterativa y diseño modular de sistemas."],
                },
                {
                    "heading": "Valor profesional",
                    "icon": "bi-lightbulb",
                    "items": ["Base para definir requisitos y validar cambios iterativos junto a usuarios reales."],
                },
            ],
        },
        {
            "label": "Innovación y Emprendimiento",
            "issuer": "INACAP",
            "hours": "216 h",
            "badge": "216 horas",
            "date": "30 de noviembre de 2026",
            "icon": "bi-lightbulb",
            "text": "Certificado INACAP de 216 horas en formulación de propuestas de valor y soluciones innovadoras.",
            "evidence": {
                "src": f"{certificate_assets}/cert-innovacion-emprendimiento.webp",
                "alt": "Certificado INACAP en Innovación y Emprendimiento",
                "caption": "Innovación y Emprendimiento — 216 h (INACAP).",
            },
            "sections": [
                {
                    "heading": "Qué acredita",
                    "icon": "bi-patch-check",
                    "items": ["Identificación de oportunidades y evaluación de soluciones orientadas a necesidades concretas."],
                },
                {
                    "heading": "Valor profesional",
                    "icon": "bi-lightbulb",
                    "items": ["Conecta decisiones técnicas con problemas operativos reales."],
                },
            ],
        },
        {
            "label": "CCNAv7: Introduction to Networks",
            "issuer": "Cisco Networking Academy",
            "hours": "Cisco",
            "badge": "Cisco",
            "date": "03 de agosto de 2023",
            "icon": "bi-diagram-3-fill",
            "text": "Curso oficial de Cisco Networking Academy sobre fundamentos de redes, TCP/IP, LAN y diagnóstico de conectividad.",
            "evidence": {
                "src": f"{certificate_assets}/cert-ccna-introduction-networks.jpg",
                "alt": "Certificado CCNAv7 Introduction to Networks",
                "caption": "CCNAv7: Introduction to Networks — Cisco Networking Academy.",
            },
            "gallery": [
                {
                    "src": f"{certificate_assets}/cert-ccna-course-completion.jpg",
                    "alt": "Certificado de finalización del curso CCNA Introduction to Networks",
                    "caption": "Finalización del curso: direccionamiento IPv4/IPv6, fundamentos LAN y troubleshooting.",
                }
            ],
            "sections": [
                {
                    "heading": "Qué acredita",
                    "icon": "bi-patch-check",
                    "items": ["Finalización del curso Introduction to Networks: fundamentos de redes TCP/IP y conectividad."],
                },
                {
                    "heading": "Valor profesional",
                    "icon": "bi-lightbulb",
                    "items": ["Aporta base para diagnosticar conectividad LAN, VPN y bloqueos de firewall entre clientes y servidores."],
                },
            ],
        },
        {
            "label": "Google AI Essentials",
            "issuer": "Google / Coursera",
            "hours": "5 cursos",
            "badge": "5 cursos",
            "date": "15 de agosto de 2026",
            "icon": "bi-stars",
            "text": "Programa especializado de 5 cursos completado en Google / Coursera.",
            "evidence": {
                "src": f"{certificate_assets}/cert-google-ai-essentials.webp",
                "alt": "Certificado Google AI Essentials",
                "caption": "Google AI Essentials (5 cursos) — Google / Coursera.",
            },
            "sections": [
                {
                    "heading": "Qué acredita",
                    "icon": "bi-patch-check",
                    "items": ["Finalización del programa oficial de 5 cursos de Google y Coursera."],
                },
                {
                    "heading": "Valor profesional",
                    "icon": "bi-lightbulb",
                    "items": ["Formación complementaria en productividad, análisis y documentación técnica."],
                },
            ],
        },
    ]


def index(request):
    """Render the portfolio page as an interactive Anime.js bubble universe."""
    linkedin_url = "https://linkedin.com/in/sebastian-espindola-46a521334"
    github_url = "https://github.com/sebastian123431"
    linkedin_qr = f"https://api.qrserver.com/v1/create-qr-code/?size=150x150&data={quote_plus(linkedin_url)}"
    campus_query = "INACAP Sede La Serena, Av. Francisco de Aguirre 389, La Serena, Chile"
    campus_lat = -29.9068
    campus_lng = -71.2502
    campus_map = f"https://www.google.com/maps?q={quote_plus(campus_query)}&output=embed"
    campus_link = f"https://www.google.com/maps/search/?api=1&query={quote_plus(campus_query)}"
    controlbins_logo = versioned_static("portafoliosapp/images/controlbins-logo.png")
    cv_src = versioned_static(CV_ASSET)

    def controlbins_view(filename):
        return versioned_static(f"portafoliosapp/projects/controlbins/views/{filename}")

    encrypted_linkedin = encrypt_value(linkedin_url)
    encrypted_github = encrypt_value(github_url)
    email_action = {"label": CONTACT_EMAIL, "href": EMAIL_URL, "icon": "bi-envelope"}
    phone_action = {"label": CONTACT_PHONE, "href": PHONE_URL, "icon": "bi-telephone"}
    timeline = _experience_timeline()
    certificates = _certificates_catalog()

    context = {
        "name": "Sebastián Espíndola",
        "role": "Ingeniero en Informática | Desarrollo de software y seguridad de aplicaciones",
        "title": "Desarrollo e integración de sistemas, seguridad de aplicaciones, aseguramiento de calidad (QA) y soporte técnico.",
        "tech_stack": "AppSec · Python · Django · C# · Kotlin · SQL Server",
        "tagline": "Definir los riesgos reales, decidir las defensas y validar cada cambio con pruebas.",
        "site_css_src": versioned_static("portafoliosapp/css/style.css"),
        "site_js_src": versioned_static("portafoliosapp/js/main.js"),
        "cv_src": cv_src,
        "summary": (
            "Ingeniero en Informática con experiencia en desarrollo e integración de sistemas web, móviles y de escritorio, "
            "seguridad de aplicaciones y aseguramiento de calidad (QA). Lideré la puesta en producción de ControlBins "
            "(100 % del control de bins), analicé tráfico HTTP y validé mecanismos de protección de API en tiempo real."
        ),
        "contact": {
            "email": CONTACT_EMAIL,
            "phone": CONTACT_PHONE,
            "location": "Vicuña, Coquimbo, Chile",
            "linkedin": linkedin_url,
            "github": github_url,
            "linkedin_qr": linkedin_qr,
        },
        "contact_protected": {
            "linkedin": encrypted_linkedin,
            "github": encrypted_github,
        },
        "experience_timeline": timeline,
        "education": {
            "degree": "Ingeniería en Informática",
            "institution": "INACAP, Sede La Serena",
            "graduation": "Abril 2025",
        },
    }

    seguridad_case = {
        "id": "seguridad-aplicaciones",
        "label": "Seguridad de aplicaciones",
        "icon": "bi-shield-lock",
        "kind": "case",
        "badge": "Caso de estudio · Seguridad",
        "content": (
            "Análisis de logs reales en producción sobre un servidor Django conectado a clientes de escritorio "
            "y diseño de defensas de autenticación, anti-replay y mitigación de abuso validadas en desarrollo."
        ),
        "text": "Análisis de logs en producción, autenticación HMAC-SHA256 con desafío-respuesta, anti-replay y pruebas de carga.",
        "minuta": {
            "title": "Resumen del caso de seguridad",
            "summary": "Definí qué amenazas atender, analicé los logs reales de producción, decidí las defensas y validé cada cambio con pruebas.",
            "points": [
                "Logs de producción: actividad externa automatizada (escáneres y bots en nube), sin intrusiones exitosas en los registros revisados.",
                "Defensas validadas en desarrollo (despliegue pendiente): HMAC-SHA256 challenge-response, anti-replay, cifrado API/WebSocket, bloqueo temprano de path traversal y protección progresiva contra fuerza bruta y password spraying.",
                "Validación: latencia con 10 clientes en producción y carga con 20 clientes simultáneos en desarrollo (excepciones SQLite de 1.048 a 0; descargas completas de 0/60 a 60/60).",
            ],
            "outcome": "Caso de estudio dedicado con diagramas propios y sin exposición de IPs, rutas internas, cuentas ni logs sin anonimizar.",
        },
        "sections": [
            {
                "heading": "Qué observé en producción",
                "icon": "bi-search",
                "items": [
                    "Analicé logs de un servidor Django en producción: se registró actividad externa automatizada (escáneres y bots en nube), sin intrusiones exitosas en los registros revisados.",
                    "Detecté escaneos por path traversal durante el proceso y definí un bloqueo temprano.",
                ],
            },
            {
                "heading": "Decisiones de seguridad (validado en desarrollo; despliegue pendiente)",
                "icon": "bi-shield-check",
                "items": [
                    "Definí requisitos y validé autenticación HMAC-SHA256 con desafío-respuesta, protección anti-replay y cifrado de la comunicación API/WebSocket.",
                    "Definí y validé bloqueo temprano ante path traversal y protección progresiva contra fuerza bruta y password spraying.",
                ],
            },
            {
                "heading": "Validación con pruebas",
                "icon": "bi-speedometer2",
                "items": [
                    "Pruebas de latencia con 10 clientes en producción.",
                    "Pruebas de carga con 20 clientes simultáneos en desarrollo con transmisión en tiempo real sin errores ni pérdida de datos (excepciones SQLite de 1.048 a 0; descargas completas de 0/60 a 60/60).",
                ],
            },
            {
                "heading": "Cómo trabajé",
                "icon": "bi-person-check",
                "items": [
                    "Definí qué amenazas atender, analicé los logs reales de producción, decidí las defensas y validé cada cambio con pruebas.",
                    "Documenté el proceso mediante manuales de usuario y bitácora técnica diaria.",
                ],
            },
        ],
        "architecture": [
            "Clientes C# WinForms",
            "HMAC-SHA256 + Anti-replay",
            "API REST / WebSockets Django",
            "Bloqueo temprano + Rate limiting",
            "Pruebas de latencia y carga",
        ],
        "note": "Sin datos sensibles: no se publican IPs, hostnames, rutas de administración, claves, cuentas ni logs sin anonimizar.",
        "actions": [
            {
                "label": "Ver caso de estudio de seguridad",
                "type": "case-study",
                "href": reverse("seguridad_aplicaciones_study"),
                "title": "Seguridad de aplicaciones",
                "icon": "bi-shield-lock",
            },
        ],
        "tags": ["HMAC-SHA256", "Challenge-Response", "Anti-replay", "Path traversal", "Rate limiting", "Django"],
    }

    controlbins_case = {
        "id": "controlbins-case",
        "label": "ControlBins",
        "icon": "bi-box-seam",
        "image": controlbins_logo,
        "kind": "case",
        "badge": "Caso de estudio · Producción",
        "content": (
            "Sistema de trazabilidad en producción que logró el 100 % del control de bins mediante "
            "una app Android offline-first en Kotlin, API Django REST Framework, SQL Server y panel web."
        ),
        "text": "App Android offline-first (Kotlin, Room, Retrofit, WorkManager) + API Django REST Framework + SQL Server + panel web.",
        "minuta": {
            "title": "Minuta del proyecto",
            "summary": "Caso de estudio visual basado en capturas autorizadas: captura móvil offline-first, API REST, base de datos central y panel web con reportes e históricos.",
            "points": [
                "App Android en Kotlin con SQLite/Room, Retrofit y WorkManager para operar sin conexión.",
                "Sincronización cada 30 segundos con reenvío de pendientes, validación de duplicados y alertas de fallas de sync.",
                "Permisos por rol, respaldos semanales, datos históricos separados por año y reportes a Excel.",
            ],
            "outcome": "100 % del control de bins digitalizado. Por confidencialidad, no se publican código fuente ni cifras operacionales reales.",
        },
        "sections": [
            {
                "heading": "Arquitectura y captura móvil",
                "icon": "bi-phone",
                "items": [
                    "App Android en Kotlin con SQLite local, Room, Retrofit y WorkManager para operación offline-first.",
                    "Sincronización automática cada 30 segundos con reenvío de pendientes y alertas de fallas de sincronización.",
                ],
            },
            {
                "heading": "Backend, datos y control de acceso",
                "icon": "bi-diagram-3",
                "items": [
                    "API en Django REST Framework conectada a SQL Server con validación de duplicados y permisos por rol.",
                    "Respaldos semanales, datos históricos separados por año, panel web y reportes a Excel.",
                ],
            },
            {
                "heading": "Calidad y flujo de trabajo",
                "icon": "bi-check2-circle",
                "items": [
                    "Pruebas de API con Postman y control de versiones con Git y GitHub.",
                    "100 % del control de bins en operación en Frutícola y Exportadora Atacama Ltda. (Dic 2023 – Jul 2025).",
                ],
            },
        ],
        "architecture": [
            "Android Kotlin (Room / Retrofit / WorkManager)",
            "SQLite offline-first",
            "Django REST Framework",
            "SQL Server + históricos por año",
            "Panel web y reportes Excel",
        ],
        "note": "Por confidencialidad, no se publican cifras reales (bins, despachos ni kilos), clientes, productores, receptores ni código fuente.",
        "actions": [
            {
                "label": "Abrir caso de estudio ControlBins",
                "type": "case-study",
                "href": reverse("controlbins_study"),
                "title": "ControlBins",
                "icon": "bi-diagram-3",
            },
        ],
        "tags": ["Kotlin", "Offline-first", "Room", "Retrofit", "WorkManager", "Django REST Framework", "SQL Server"],
        "gallery": [],
        "case_study": {
            "intro": (
                "ControlBins registra información operacional desde terreno y la centraliza en un panel web "
                "con reportes, históricos por año y exportación a Excel."
            ),
            "privacy": "Capturas revisadas con datos demo; sin cifras reales de la empresa ni datos sensibles.",
            "flow": ["Operación", "App Android Kotlin", "API Django REST", "SQL Server", "Panel web", "Reportes Excel e históricos"],
            "areas": [
                {
                    "title": "Captura offline-first",
                    "icon": "bi-phone",
                    "summary": "App Android con SQLite/Room, Retrofit y WorkManager, sincronización cada 30 s y reenvío de pendientes.",
                },
                {
                    "title": "Panel web e históricos",
                    "icon": "bi-display",
                    "summary": "Consulta con permisos por rol, alertas de fallas de sync, respaldos semanales, históricos por año y reportes a Excel.",
                },
            ],
            "screens": [
                {"id": "login", "title": "Inicio de sesión", "group": "Acceso", "src": controlbins_view("login.png"), "description": "Acceso con permisos por rol al panel web de ControlBins.", "flow": ["Inicio de sesión", "Panel principal"], "next": "dashboard"},
                {"id": "dashboard", "title": "Panel principal", "group": "Dashboard", "src": controlbins_view("dashboard.png"), "description": "Centraliza el acceso a reportes, históricos y alertas operativas.", "flow": ["Panel principal", "Despachos", "Bins", "Semillas", "Línea de tiempo"]},
                {"id": "dispatch-report", "title": "Reporte de despachos", "group": "Despachos", "src": controlbins_view("dispatch-report.png"), "description": "Consulta de despachos registrados con exportación a Excel.", "flow": ["Panel principal", "Reporte de despachos", "Detalle de despacho"], "next": "dispatch-detail"},
                {"id": "dispatch-detail", "title": "Detalle de despacho", "group": "Despachos", "src": controlbins_view("dispatch-detail.png"), "description": "Vista de detalle para revisar cada operación de despacho.", "flow": ["Reporte de despachos", "Detalle de despacho"]},
                {"id": "bins-report", "title": "Reporte de Bins", "group": "Bins", "src": controlbins_view("bins-report.png"), "description": "Consulta consolidada de bins con validación de duplicados.", "flow": ["Panel principal", "Reporte de Bins"]},
                {"id": "seed-count", "title": "Conteo de semillas", "group": "Semillas", "src": controlbins_view("seed-count.png"), "description": "Módulo de consulta de registros asociados al conteo de semillas.", "flow": ["Panel principal", "Conteo de semillas"]},
                {"id": "timeline", "title": "Línea de tiempo", "group": "Análisis", "src": controlbins_view("timeline.png"), "description": "Visualización temporal para revisar la evolución de datos por año.", "flow": ["Panel principal", "Línea de tiempo"]},
                {"id": "bins-history", "title": "Histórico de Bins", "group": "Históricos", "src": controlbins_view("bins-history.png"), "description": "Consulta de datos históricos de bins separados por año.", "flow": ["Históricos", "Histórico de Bins"]},
                {"id": "dispatch-history", "title": "Histórico de Despachos", "group": "Históricos", "src": controlbins_view("dispatch-history.png"), "description": "Consulta histórica de despachos separados por año.", "flow": ["Históricos", "Histórico de Despachos", "Detalle histórico"], "next": "dispatch-history-detail"},
                {"id": "dispatch-history-detail", "title": "Detalle histórico de despacho", "group": "Históricos", "src": controlbins_view("dispatch-history-detail.png"), "description": "Detalle en modo lectura de un registro histórico.", "flow": ["Histórico de Despachos", "Detalle histórico"]},
                {"id": "seed-history", "title": "Histórico de Conteo de Semillas", "group": "Históricos", "src": controlbins_view("seed-history.png"), "description": "Consulta histórica de conteo de semillas por periodo.", "flow": ["Históricos", "Histórico de Semillas"]},
                {"id": "field-history", "title": "Color por Cuartel", "group": "Análisis histórico", "src": controlbins_view("field-history.png"), "description": "Visualización histórica por cuartel y calendario.", "flow": ["Históricos", "Color por Cuartel"]},
                {"id": "not-found", "title": "Página no encontrada", "group": "Manejo de error", "src": controlbins_view("not-found.png"), "description": "Evidencia secundaria de manejo visual de navegación 404.", "flow": ["Navegación", "404"], "secondary": True},
            ],
        },
        "simulation": {
            "title": "Flujo de sincronización offline-first",
            "summary": "Ejemplo con datos ficticios de cómo un registro en terreno se guarda en SQLite/Room y se sincroniza cada 30 segundos con reenvío de pendientes.",
            "sample": {
                "id_bin": "BIN-DEMO-01",
                "fecha_cosecha": "2026-01-18",
                "estado": "disponible",
                "sync": "pendiente -> sincronizado",
            },
            "steps": [
                {"label": "Ingreso en terreno", "icon": "bi-phone", "detail": "Registro del bin desde la app Android en Kotlin."},
                {"label": "Validación de duplicados", "icon": "bi-shield-check", "detail": "La app verifica campos obligatorios y evita registros duplicados antes de encolar."},
                {"label": "Guardado sin conexión", "icon": "bi-database", "detail": "Almacenamiento local en SQLite/Room para operar sin pérdida de datos cuando falla la red."},
                {"label": "Cola de pendientes", "icon": "bi-list-task", "detail": "WorkManager gestiona la sincronización cada 30 segundos y el reenvío de pendientes."},
                {"label": "Envío por API REST", "icon": "bi-cloud-upload", "detail": "Retrofit envía el registro al backend en Django REST Framework."},
                {"label": "Persistencia y alertas", "icon": "bi-server", "detail": "El servidor guarda en SQL Server, respalda semanalmente y reporta alertas si ocurre una falla de sync."},
            ],
        },
    }

    etiquetador_case = {
        "id": "etiquetado-tiempo-real",
        "label": "Actualización de sistema",
        "icon": "bi-pc-display-horizontal",
        "kind": "case",
        "badge": "Caso de estudio · Producción",
        "content": (
            "Reconstrucción de una aplicación de escritorio en C# WinForms para generar etiquetas, "
            "integrada a un portal y API Django con sincronización en tiempo real mediante REST y WebSockets."
        ),
        "text": "Definición de requisitos, validación de reconstrucción C# WinForms + portal/API Django en tiempo real y pruebas de carga.",
        "sections": [
            {
                "heading": "Mi rol y alcance (2026)",
                "icon": "bi-person-check",
                "items": [
                    "Definí requisitos y validé la reconstrucción de la aplicación de escritorio (C# WinForms) para generar etiquetas, integrada al portal y API Django con sincronización en tiempo real.",
                    "Definí requisitos, decidí criterios técnicos y validé cada iteración con pruebas, manuales de usuario y bitácora técnica diaria.",
                ],
            },
            {
                "heading": "Seguridad y rendimiento validados",
                "icon": "bi-shield-check",
                "items": [
                    "Autenticación HMAC-SHA256 con desafío-respuesta, protección anti-replay y cifrado API/WebSocket: validado en desarrollo; despliegue pendiente.",
                    "Pruebas de latencia con 10 clientes en producción; carga con 20 clientes simultáneos en desarrollo sin errores ni pérdida de datos (excepciones SQLite de 1.048 a 0; descargas completas de 0/60 a 60/60).",
                ],
            },
        ],
        "architecture": [
            "Clientes C# WinForms (.NET)",
            "API REST / WebSockets (Django Channels / ASGI)",
            "HMAC-SHA256 + Anti-replay",
            "Portal web Django",
        ],
        "note": "Por confidencialidad no se publica código fuente, datos de la empresa ni detalles internos del entorno.",
        "actions": [
            {
                "label": "Ver caso de estudio de seguridad y carga",
                "type": "case-study",
                "href": reverse("seguridad_aplicaciones_study"),
                "title": "Seguridad de aplicaciones",
                "icon": "bi-shield-lock",
            },
        ],
        "tags": ["C#", "WinForms", ".NET", "Django", "Channels", "WebSockets", "ASGI", "HMAC-SHA256"],
    }

    auditoria_datos_case = {
        "id": "auditoria-datos",
        "label": "Auditoría de datos",
        "icon": "bi-database-check",
        "kind": "case",
        "badge": "Experiencia empresarial",
        "content": (
            "Auditoría y corrección de inconsistencias en registros operacionales "
            "para preparar la carga de información histórica separada por año."
        ),
        "text": "Análisis SQL/T-SQL de inconsistencias, validación de duplicados y conciliación de registros históricos.",
        "sections": [
            {
                "heading": "Trabajo realizado",
                "icon": "bi-search",
                "items": [
                    "Audité inconsistencias en los datos de los registros para la carga de información histórica.",
                    "Ejecuté consultas SQL/T-SQL en SQL Server para detectar anomalías y registros duplicados o inconsistentes.",
                    "Validé reglas de negocio, conciliación de registros y respaldos previos antes de aplicar correcciones.",
                ],
            },
            {
                "heading": "Aporte operativo",
                "icon": "bi-shield-check",
                "items": [
                    "Conservación ordenada de datos históricos separados por año y reportes confiables en Excel y panel web.",
                ],
            },
        ],
        "architecture": [
            "SQL Server / T-SQL",
            "Detección de duplicados",
            "Validación de consistencia",
            "Históricos por año",
        ],
        "note": "Por confidencialidad, no se publican cifras reales, clientes, productores ni registros de la empresa.",
        "tags": ["SQL/T-SQL", "SQL Server", "Calidad de datos", "Auditoría", "Históricos", "Excel"],
        "actions": [],
    }

    continuidad_operativa_case = {
        "id": "continuidad-operativa",
        "label": "Continuidad operativa",
        "icon": "bi-router",
        "kind": "case",
        "badge": "Soporte e infraestructura",
        "content": (
            "Diagnóstico de conectividad, soporte técnico integral y respaldos periódicos "
            "para mantener la continuidad diaria de equipos, redes y servicios internos."
        ),
        "text": "Soporte de notebooks, particiones, redes LAN/VPN, diagnóstico de bloqueos de firewall e impresoras Zebra y Xerox.",
        "sections": [
            {
                "heading": "Soporte y conectividad",
                "icon": "bi-tools",
                "items": [
                    "Soporte a notebooks, particiones e instalación de software corporativo.",
                    "Diagnóstico de redes TCP/IP, LAN, VPN y resolución de bloqueos de firewall.",
                    "Atención técnica y conectividad de impresoras Zebra y Xerox en operación.",
                ],
            },
            {
                "heading": "Continuidad y respaldo",
                "icon": "bi-hdd-stack",
                "items": [
                    "Respaldos semanales de base de datos y alertas ante fallas de sincronización.",
                    "Documentación operativa mediante manuales de usuario y bitácora técnica diaria.",
                ],
            },
        ],
        "architecture": [
            "Redes TCP/IP · LAN · VPN",
            "Diagnóstico de firewall",
            "Impresoras Zebra y Xerox",
            "Respaldos semanales",
        ],
        "tags": ["TCP/IP", "LAN", "VPN", "Firewall", "Zebra / Xerox", "Windows Server", "Ubuntu"],
        "actions": [],
    }

    contratos_agiles_case = {
        "id": "contratos-agiles",
        "label": "Contratos Ágiles",
        "icon": "bi-file-earmark-text",
        "kind": "case",
        "badge": "Caso de estudio · No implementado",
        "content": (
            "Caso de estudio web en Django orientado a digitalizar y automatizar la generación "
            "de contratos laborales y la gestión de trabajadores temporales. No fue implementado "
            "en producción por falta de tiempo y gestión."
        ),
        "text": "Caso de estudio en Django, JavaScript, HTML5 y CSS3. No implementado en producción por falta de tiempo y gestión.",
        "minuta": {
            "title": "Alcance del caso de estudio",
            "summary": (
                "Prototipo funcional desarrollado en equipo como proyecto de título para centralizar "
                "trabajadores, plantillas contractuales y procesos administrativos."
            ),
            "points": [
                "Aplicación web Django con módulos de trabajadores, cargos, plantillas de contrato, asistencia y reportes.",
                "Validado a nivel funcional como caso de estudio; no se llevó a producción por falta de tiempo y gestión.",
                "Permite navegar una demostración interactiva de los flujos construidos.",
            ],
            "outcome": "Se presenta con total transparencia como caso de estudio funcional no desplegado en producción.",
        },
        "sections": [
            {
                "heading": "Estado y transparencia",
                "icon": "bi-info-circle",
                "items": [
                    "Desarrollado como caso de estudio y proyecto de título; no fue implementado en producción por falta de tiempo y gestión.",
                    "Se conserva en el portafolio como referencia técnica de arquitectura web, modelamiento de datos y automatización documental.",
                ],
            },
            {
                "heading": "Qué construí y validé",
                "icon": "bi-diagram-3",
                "items": [
                    "Participación en desarrollo backend y frontend con Python, Django, JavaScript, HTML5, CSS3 y base de datos relacional.",
                    "Módulos de gestión de trabajadores, cargos, plantillas contractuales, asistencia y reportes.",
                    "Pruebas funcionales y revisión de flujos administrativos.",
                ],
            },
        ],
        "architecture": [
            "Python / Django",
            "JavaScript · HTML5 · CSS3",
            "Base de datos relacional",
            "Automatización documental",
        ],
        "note": "Caso de estudio funcional no implementado en producción por falta de tiempo y gestión.",
        "actions": [
            {
                "label": "Abrir demo de caso de estudio",
                "type": "case-study",
                "href": reverse("contratos_agiles:login"),
                "title": "Contratos Ágiles",
                "icon": "bi-window-fullscreen",
            },
        ],
        "tags": ["Caso de estudio", "Django", "JavaScript", "HTML5", "CSS3", "Base de datos relacional"],
    }

    villa_del_chef_case = {
        "id": "villa-del-chef",
        "label": "Villa del Chef",
        "icon": "bi-controller",
        "kind": "case",
        "badge": "Hobby · Prototipo personal",
        "content": (
            "Proyecto de hobby que unifica un prototipo personal de videojuego 2D en C# con una herramienta "
            "propia en Python para experimentar con recursos gráficos y ciclos de animación de personajes."
        ),
        "text": "Hobby personal: prototipo 2D en C# y herramienta en Python para automatizar sprites y animaciones.",
        "sections": [
            {
                "heading": "Prototipo 2D (Hobby)",
                "icon": "bi-controller",
                "items": [
                    "Prototipo personal de videojuego 2D desarrollado en C# con desplazamiento por mapa, interfaz interactiva y mecánicas en exploración.",
                    "Proyecto recreativo en pausa/iteración personal, sin carácter comercial ni productivo.",
                ],
            },
            {
                "heading": "Herramienta de personajes y sprites",
                "icon": "bi-person-bounding-box",
                "items": [
                    "Herramienta experimental en Python creada a partir del mismo hobby para procesar hojas de sprites propias y explorar reutilización de ciclos de animación entre personajes.",
                    "Resultados parciales orientados a aprendizaje personal y automatización de recursos gráficos.",
                ],
            },
        ],
        "architecture": [
            "C# (prototipo 2D)",
            "Python (herramienta de sprites)",
            "Pruebas con Pytest",
            "Repositorios en GitHub",
        ],
        "note": "Proyecto personal de hobby con resultados parciales; no se presenta como software en producción.",
        "actions": [
            {
                "label": "Repositorio Villa del Chef",
                "href": "https://github.com/sebastian123431/villa-del-chef",
                "icon": "bi-github",
            },
            {
                "label": "Repositorio herramienta de personajes",
                "href": "https://github.com/sebastian123431/creador-de-personajes-en-si",
                "icon": "bi-github",
            },
        ],
        "tags": ["Hobby", "C#", "Python", "Pytest", "Prototipado"],
    }

    certificate_assets = "/static/portafoliosapp/images/certificates"

    education_children = [
        {
            "label": "INACAP Sede La Serena",
            "icon": "bi-geo-alt-fill",
            "kind": "location",
            "badge": "Campus",
            "map_embed": campus_map,
            "map_link": campus_link,
            "map_address": "Av. Francisco de Aguirre 389, La Serena",
            "route": True,
            "route_destination": campus_query,
            "route_destination_name": "INACAP Sede La Serena",
            "route_destination_lat": campus_lat,
            "route_destination_lng": campus_lng,
            "route_fallback_origin": "Vicuña, Coquimbo, Chile",
            "route_fallback_origin_lat": -30.0319,
            "route_fallback_origin_lng": -70.7081,
            "directions_link": f"https://www.google.com/maps/dir/?api=1&destination={quote_plus(campus_query)}&travelmode=driving",
            "text": "Sede donde cursé Ingeniería en Informática. La ruta se calcula solo si el visitante decide compartir su ubicación.",
        },
        {
            "label": context["education"]["degree"],
            "icon": "bi-mortarboard-fill",
            "kind": "degree",
            "badge": "Titulado abril 2025",
            "text": "Título profesional de Ingeniero en Informática obtenido en INACAP Sede La Serena (abril 2025).",
            "issuer": "Instituto Profesional INACAP",
            "date": "08 de abril de 2025",
            "evidence": {
                "src": f"{certificate_assets}/titulo-ingeniero-informatica.webp",
                "alt": "Certificado de título de Ingeniero en Informática",
                "caption": "Título profesional de Ingeniero en Informática — INACAP (abril 2025).",
            },
            "sections": [
                {
                    "heading": "Qué acredita",
                    "icon": "bi-patch-check",
                    "items": ["Formación profesional en desarrollo de software, bases de datos, redes y soporte tecnológico."],
                },
                {
                    "heading": "Valor profesional",
                    "icon": "bi-lightbulb",
                    "items": ["Base técnica para integrar sistemas web, móviles y de escritorio con criterio de seguridad."],
                },
            ],
        },
    ] + [
        {
            "label": cert["label"],
            "icon": cert["icon"],
            "kind": "certificate",
            "badge": cert["badge"],
            "text": cert["text"],
            "issuer": cert["issuer"],
            "date": cert["date"],
            "evidence": cert["evidence"],
            **({"gallery": cert["gallery"]} if "gallery" in cert else {}),
            "sections": cert["sections"],
        }
        for cert in certificates
    ]

    bubbles = [
        {
            "id": "profile",
            "label": "Perfil",
            "color": "#7cff2f",
            "icon": "bi-person-badge",
            "type": "center",
            "content": context["summary"],
            "name": context["name"],
            "title": context["role"],
            "subtitle": context["title"],
            "tagline": context["tagline"],
            "stats": ["AppSec", "Python", "Django", "C#", "Kotlin", "SQL Server"],
            "actions": [
                {
                    "label": "Ver perfil profesional",
                    "href": "/bibliografia/",
                    "icon": "bi-person-vcard",
                },
            ],
            "sections": [
                {
                    "heading": "Cómo trabajo",
                    "icon": "bi-shield-check",
                    "items": [
                        "Defino requisitos y qué amenazas atender a partir del análisis real de la operación y los logs.",
                        "Decido las defensas e integraciones técnicas y valido cada cambio con pruebas funcionales, de latencia y de carga.",
                        "Mantengo trazabilidad del trabajo mediante manuales de usuario y bitácora técnica diaria.",
                    ],
                },
                {
                    "heading": "Línea de tiempo",
                    "icon": "bi-clock-history",
                    "items": [
                        "2026 — Proyectos y mejoras de sistemas (Frutícola y Exportadora Atacama Ltda., contrato por obra o faena): etiquetador C# WinForms + portal/API Django en tiempo real, análisis de logs y seguridad de aplicaciones.",
                        "Abril 2025 — Titulación de Ingeniero en Informática (INACAP Sede La Serena).",
                        "Dic 2023 – Jul 2025 — Asistente de Informática (Desarrollo de Software) en Frutícola y Exportadora Atacama Ltda.: ControlBins (100 % del control de bins) y soporte técnico.",
                    ],
                },
            ],
        },
        {
            "id": "projects",
            "label": "Proyectos",
            "color": "#39ff14",
            "icon": "bi-rocket-takeoff",
            "content": "Siete proyectos y experiencias: seguridad de aplicaciones, ControlBins, actualización de sistemas, auditoría de datos, continuidad operativa, un caso de estudio no implementado y un proyecto de hobby.",
            "children": [
                seguridad_case,
                controlbins_case,
                etiquetador_case,
                auditoria_datos_case,
                continuidad_operativa_case,
                contratos_agiles_case,
                villa_del_chef_case,
            ],
        },
        {
            "id": "tech",
            "label": "Habilidades técnicas",
            "color": "#00e6ff",
            "icon": "bi-terminal",
            "content": "Diez áreas técnicas ordenadas con foco en seguridad de aplicaciones, backend, lenguajes, datos, pruebas e infraestructura.",
            "children": [
                {
                    "label": "Seguridad de aplicaciones",
                    "icon": "bi-shield-lock",
                    "level": "Foco principal",
                    "text": "Definición de requisitos de seguridad, análisis de logs reales y validación de defensas para APIs REST y WebSockets.",
                    "sections": [
                        {
                            "heading": "Controles y defensas",
                            "icon": "bi-shield-check",
                            "items": [
                                "HMAC-SHA256, challenge-response, anti-replay, CSRF y control de acceso por rol (RBAC).",
                                "Anti-fingerprinting, rate limiting, mitigación de path traversal y bloqueo temprano de rutas.",
                                "Análisis de logs HTTP, detección de tráfico automatizado y análisis de causa raíz.",
                            ],
                        },
                    ],
                    "tags": ["HMAC-SHA256", "Challenge-Response", "anti-replay", "CSRF", "RBAC", "anti-fingerprinting", "rate limiting", "path traversal"],
                },
                {
                    "label": "Backend",
                    "icon": "bi-hdd-network",
                    "level": "Principal",
                    "text": "Desarrollo e integración de APIs REST, canales en tiempo real y arquitectura cliente-servidor con Python y Django.",
                    "sections": [
                        {
                            "heading": "Stack backend y arquitectura",
                            "icon": "bi-braces",
                            "items": [
                                "Django, Django REST Framework (DRF), Django Channels, REST API, WebSockets y ASGI.",
                                "Arquitectura cliente-servidor, asincronía, middleware, ORM y JSON.",
                            ],
                        },
                    ],
                    "tags": ["Django", "DRF", "Channels", "REST", "WebSockets", "ASGI", "Middleware", "ORM", "JSON"],
                },
                {
                    "label": "Lenguajes",
                    "icon": "bi-code-slash",
                    "level": "Multilenguaje",
                    "text": "Uso de lenguajes de backend, móvil, escritorio y web para construir e integrar aplicaciones.",
                    "sections": [
                        {
                            "heading": "Lenguajes manejados",
                            "icon": "bi-terminal",
                            "items": [
                                "Python, Kotlin, Java, C, C++, C#, JavaScript y Node.js/npm.",
                                "HTML5, CSS3 y PHP (básico).",
                            ],
                        },
                    ],
                    "tags": ["Python", "Kotlin", "Java", "C", "C++", "C#", "JavaScript", "Node.js/npm", "HTML5", "CSS3", "PHP (básico)"],
                },
                {
                    "label": "Bases de datos",
                    "icon": "bi-database",
                    "level": "Relacional y NoSQL",
                    "text": "Modelado relacional, consultas SQL/T-SQL, almacenamiento local offline-first y gestión de históricos por año.",
                    "sections": [
                        {
                            "heading": "Motores y consulta",
                            "icon": "bi-table",
                            "items": [
                                "SQL/T-SQL, SQL Server, SQLite, PostgreSQL y NoSQL (MongoDB).",
                                "Respaldos semanales, históricos separados por año y optimización ante concurrencia en SQLite.",
                            ],
                        },
                    ],
                    "tags": ["SQL/T-SQL", "SQL Server", "SQLite", "PostgreSQL", "NoSQL (MongoDB)"],
                },
                {
                    "label": "Móvil y escritorio",
                    "icon": "bi-phone",
                    "level": "Android y .NET",
                    "text": "Aplicaciones Android offline-first en Kotlin y clientes de escritorio C# WinForms integrados a APIs Django.",
                    "sections": [
                        {
                            "heading": "Plataformas y librerías",
                            "icon": "bi-window-stack",
                            "items": [
                                "Android Studio, Room, Retrofit y WorkManager para captura en terreno sin conexión.",
                                ".NET y WinForms para aplicaciones de escritorio de etiquetado conectadas en tiempo real.",
                            ],
                        },
                    ],
                    "tags": ["Android Studio", "Room", "Retrofit", "WorkManager", ".NET", "WinForms"],
                },
                {
                    "label": "Pruebas",
                    "icon": "bi-clipboard-check",
                    "level": "QA y validación",
                    "text": "Validación funcional, automatizada, de API, latencia y carga concurrente antes de liberar cambios.",
                    "sections": [
                        {
                            "heading": "Tipos de pruebas aplicadas",
                            "icon": "bi-check2-square",
                            "items": [
                                "Pruebas funcionales, unitarias (Pytest), API, integración, regresión, carga y concurrencia.",
                                "Depuración, validación de datos, rollback y pruebas de latencia/carga (10 clientes en producción; 20 simultáneos en desarrollo).",
                            ],
                        },
                    ],
                    "tags": ["Funcionales", "Pytest", "API", "Integración", "Regresión", "Carga", "Concurrencia", "Rollback"],
                },
                {
                    "label": "Herramientas",
                    "icon": "bi-tools",
                    "level": "Flujo diario",
                    "text": "Herramientas de versionamiento, pruebas de endpoints, automatización en consola y documentación técnica.",
                    "sections": [
                        {
                            "heading": "Entorno de trabajo",
                            "icon": "bi-git",
                            "items": [
                                "Git, GitHub, Postman y PowerShell.",
                                "Elaboración de manuales de usuario y bitácora técnica diaria.",
                            ],
                        },
                    ],
                    "tags": ["Git", "GitHub", "Postman", "PowerShell"],
                },
                {
                    "label": "Redes",
                    "icon": "bi-router",
                    "level": "Conectividad",
                    "text": "Fundamentos de redes y diagnóstico de conectividad entre estaciones de trabajo, servicios y periféricos.",
                    "sections": [
                        {
                            "heading": "Capacidades de red",
                            "icon": "bi-diagram-3",
                            "items": [
                                "TCP/IP, LAN, VPN y análisis del comportamiento del firewall ante conexiones de red.",
                                "Base formal acreditada con Cisco CCNAv7: Introduction to Networks.",
                            ],
                        },
                    ],
                    "tags": ["TCP/IP", "LAN", "VPN", "Diagnóstico de firewall", "CCNAv7"],
                },
                {
                    "label": "Sistemas operativos",
                    "icon": "bi-pc-display",
                    "level": "Entornos",
                    "text": "Operación y soporte sobre entornos Linux y Windows para estaciones de trabajo y servidores.",
                    "sections": [
                        {
                            "heading": "Plataformas",
                            "icon": "bi-hdd",
                            "items": [
                                "Ubuntu, Windows y Windows Server.",
                                "Mantenimiento de notebooks, gestión de particiones e instalación de software corporativo.",
                            ],
                        },
                    ],
                    "tags": ["Ubuntu", "Windows", "Windows Server"],
                },
                {
                    "label": "Datos",
                    "icon": "bi-bar-chart-line",
                    "level": "Reportes y ETL",
                    "text": "Transformación, análisis y generación de reportes operativos para toma de decisiones.",
                    "sections": [
                        {
                            "heading": "Capacidades analíticas",
                            "icon": "bi-file-earmark-spreadsheet",
                            "items": [
                                "ETL, Power BI y Excel avanzado.",
                                "Exportación automatizada de reportes a Excel y consulta de datos históricos separados por año.",
                            ],
                        },
                    ],
                    "tags": ["ETL", "Power BI", "Excel avanzado"],
                },
            ],
        },
        {
            "id": "experience",
            "label": "Experiencia",
            "color": "#ff8a1c",
            "icon": "bi-briefcase",
            "image": controlbins_logo,
            "content": "Línea de tiempo en Frutícola y Exportadora Atacama Ltda.: desarrollo ControlBins y soporte (2023–2025) y proyectos de sistemas y seguridad (2026).",
            "children": [
                {
                    "label": timeline[0]["title"],
                    "icon": "bi-shield-lock",
                    "kind": "job",
                    "badge": timeline[0]["badge"],
                    "text": f'{timeline[0]["company"]} | {timeline[0]["dates"]} | {timeline[0]["type"]}. {timeline[0]["summary"]}',
                    "related_project": seguridad_case,
                    "sections": timeline[0]["sections"],
                    "tags": timeline[0]["tags"],
                },
                {
                    "label": timeline[1]["title"],
                    "icon": "bi-person-workspace",
                    "image": controlbins_logo,
                    "kind": "job",
                    "badge": timeline[1]["badge"],
                    "text": f'{timeline[1]["company"]} | {timeline[1]["dates"]} | {timeline[1]["type"]}. {timeline[1]["summary"]}',
                    "related_project": controlbins_case,
                    "sections": timeline[1]["sections"],
                    "tags": timeline[1]["tags"],
                },
            ],
        },
        {
            "id": "education",
            "label": "Estudios",
            "color": "#63ff74",
            "icon": "bi-mortarboard",
            "content": (
                "Ingeniería en Informática (INACAP Sede La Serena, abril 2025). "
                "Certificados INACAP: Arquitectura Cloud (198 h), Desarrollador Full Stack (162 h), "
                "Soporte Computacional (126 h), Diseño y Gestión de Base de Datos (126 h), "
                "Diseño Ágil de Sistemas (126 h) e Innovación y Emprendimiento (216 h); "
                "más Cisco CCNAv7: Introduction to Networks y Google AI Essentials."
            ),
            "institution": "INACAP Sede La Serena",
            "children": education_children,
        },
        {
            "id": "contact",
            "label": "Contacto",
            "color": "#ffb020",
            "icon": "bi-send",
            "content": "Disponible para oportunidades en desarrollo de software, integración de sistemas y seguridad de aplicaciones.",
            "actions": [email_action, phone_action],
            "children": [
                {"label": "Email", "icon": "bi-envelope", "text": "Escríbeme por correo electrónico.", "actions": [email_action]},
                {"label": "Teléfono", "icon": "bi-telephone", "text": "Contacto telefónico directo.", "actions": [phone_action]},
                {
                    "label": "Ubicación",
                    "icon": "bi-geo-alt",
                    "text": "Vicuña, Región de Coquimbo, Chile. Disponibilidad para trabajo remoto, híbrido flexible o presencial según acuerdo.",
                },
                {"label": "LinkedIn", "icon": "bi-linkedin", "text": "Perfil profesional con experiencia, estudios y contacto.", "href": linkedin_url, "secret_value": encrypted_linkedin, "secret_kind": "linkedin"},
                {"label": "GitHub", "icon": "bi-github", "text": "Repositorios públicos y código de proyectos.", "href": github_url, "secret_value": encrypted_github, "secret_kind": "github"},
                {"label": "WhatsApp", "icon": "bi-whatsapp", "text": "Contacto directo por WhatsApp.", "actions": [{"label": "Abrir WhatsApp", "href": "https://wa.me/56953804158", "icon": "bi-whatsapp"}]},
                {
                    "label": "Currículum",
                    "icon": "bi-file-earmark-person",
                    "text": "Currículum profesional unificado en formato PDF (Desarrollo de software y Seguridad de aplicaciones).",
                    "actions": [
                        {
                            "label": "Ver CV (PDF)",
                            "subtitle": "Currículum unificado · Desarrollo y Seguridad · PDF",
                            "href": cv_src,
                            "icon": "bi-file-earmark-pdf",
                        },
                    ],
                },
            ],
        },
        {
            "id": "languages",
            "label": "Idiomas",
            "color": "#9bff6b",
            "icon": "bi-translate",
            "content": "Español nativo e inglés nivel intermedio.",
            "children": [
                {"label": "Español", "icon": "bi-chat-quote", "level": "Nativo", "text": "Idioma nativo para levantamiento de requisitos, documentación técnica, manuales de usuario y trabajo en equipo."},
                {"label": "Inglés", "icon": "bi-globe2", "level": "Intermedio", "text": "Lectura de documentación técnica, logs, estándares de seguridad y cursos especializados."},
            ],
        },
    ]

    context["bubbles_json"] = json.dumps(bubbles, ensure_ascii=False)
    response = TemplateResponse(request, "templatesapp/index.html", context)
    response.render()
    response.context = response.context_data
    return response


def bibliografia(request):
    """Render the biography/bibliography page with the portrait, timeline, and certificates."""
    cv_src = versioned_static(CV_ASSET)
    context = {
        "name": "Sebastián Espíndola",
        "role": "Ingeniero en Informática | Desarrollo de software y seguridad de aplicaciones",
        "github_url": "https://github.com/sebastian123431",
        "linkedin_url": "https://linkedin.com/in/sebastian-espindola-46a521334",
        "email_url": EMAIL_URL,
        "phone_url": PHONE_URL,
        "cv_src": cv_src,
        "portrait_src": versioned_static("portafoliosapp/images/portrait/yo.png"),
        "portrait_webp_src": versioned_static("portafoliosapp/images/portrait/yo.webp"),
        "bio_css_src": versioned_static("portafoliosapp/DigitalPortrait/DigitalPortrait.css"),
        "bio_js_src": versioned_static("portafoliosapp/DigitalPortrait/DigitalPortrait.js"),
        "experience_timeline": _experience_timeline(),
        "certificates": _certificates_catalog(),
    }
    return TemplateResponse(request, "templatesapp/bibliografia.html", context)


def seguridad_aplicaciones_study(request):
    """Render the dedicated Application Security case study page."""
    cv_src = versioned_static(CV_ASSET)
    context = {
        "title": "Seguridad de Aplicaciones · Caso de Estudio — Sebastián Espíndola",
        "name": "Sebastián Espíndola",
        "cv_src": cv_src,
        "bot_demo_video_src": versioned_static("portafoliosapp/images/security/bot-requests-demo.mp4"),
        "bot_demo_poster_src": versioned_static("portafoliosapp/images/security/bot-requests-demo-poster.png"),
        "bot_demo_video_src": versioned_static("portafoliosapp/images/security/bot-requests-demo.mp4"),
        "bot_demo_poster_src": versioned_static("portafoliosapp/images/security/bot-requests-demo-poster.png"),
        "status_items": [
            {
                "item": "Análisis de logs reales de servidor Django (tráfico automatizado, escáneres y bots en nube; sin intrusiones exitosas)",
                "env": "Producción",
                "state": "Ejecutado y documentado",
                "is_prod": True,
            },
            {
                "item": "Pruebas de latencia con 10 clientes",
                "env": "Producción",
                "state": "Validado",
                "is_prod": True,
            },
            {
                "item": "Autenticación HMAC-SHA256 con desafío-respuesta (challenge-response)",
                "env": "Desarrollo",
                "state": "Validado",
                "is_prod": True,
            },
            {
                "item": "Protección anti-replay y cifrado de la comunicación API/WebSocket",
                "env": "Desarrollo",
                "state": "Validado",
                "is_prod": True,
            },
            {
                "item": "Bloqueo temprano frente a escaneos por path traversal",
                "env": "Desarrollo",
                "state": "Validado",
                "is_prod": True,
            },
            {
                "item": "Protección progresiva contra fuerza bruta y password spraying",
                "env": "Desarrollo",
                "state": "Validado",
                "is_prod": True,
            },
            {
                "item": "Pruebas de carga con 20 clientes simultáneos (SQLite 1.048 -> 0; descargas 0/60 -> 60/60)",
                "env": "Desarrollo",
                "state": "Validado",
                "is_prod": True,
            },
        ],
    }
    return TemplateResponse(request, "templatesapp/seguridad_aplicaciones.html", context)


def controlbins_study(request):
    """Render the interactive ControlBins case study and dashboard evidence viewer."""
    def controlbins_view(filename):
        return versioned_static(f"portafoliosapp/projects/controlbins/views/{filename}")

    screens = [
        {
            "id": "login",
            "title": "Inicio de sesión",
            "group": "Acceso",
            "category": "operational",
            "src": controlbins_view("login.png"),
            "description": "Punto de acceso con permisos por rol al panel web de ControlBins.",
            "flow": ["Inicio de sesión", "Panel principal"],
            "next": "dashboard",
            "next_label": "Ir al panel principal →",
            "badge": "Autenticación",
            "highlights": [
                "Control de acceso por rol",
                "Punto de entrada al panel web operativo",
                "Interfaz orientada a consulta y gestión diaria",
            ],
        },
        {
            "id": "dashboard",
            "title": "Panel principal",
            "group": "Dashboard",
            "category": "operational",
            "src": controlbins_view("dashboard.png"),
            "description": "Centraliza accesos a reportes de despachos, bins, conteos de semillas, línea de tiempo y alertas de sincronización.",
            "flow": ["Inicio", "Panel principal", "Módulos de gestión"],
            "next": "dispatch-report",
            "next_label": "Ver Reporte de despachos →",
            "badge": "Panel web",
            "highlights": [
                "Accesos directos a los módulos de reportes e históricos",
                "Visualización operativa sobre datos sincronizados desde la app Android",
                "Soporte a revisión diaria de registros",
            ],
        },
        {
            "id": "dispatch-report",
            "title": "Reporte de despachos",
            "group": "Despachos",
            "category": "operational",
            "src": controlbins_view("dispatch-report.png"),
            "description": "Vista para consultar y filtrar despachos registrados, exportar reportes a Excel y revisar el detalle.",
            "flow": ["Panel principal", "Reporte de despachos", "Detalle de despacho"],
            "next": "dispatch-detail",
            "next_label": "Ver Detalle de despacho →",
            "badge": "Reportes",
            "highlights": [
                "Filtros por temporada, fecha y sector",
                "Exportación de reportes a Excel",
                "Acceso directo a la vista de detalle",
            ],
        },
        {
            "id": "dispatch-detail",
            "title": "Detalle de despacho",
            "group": "Despachos",
            "category": "operational",
            "src": controlbins_view("dispatch-detail.png"),
            "description": "Permite revisar el detalle individual de una operación de despacho con datos demo.",
            "flow": ["Reporte de despachos", "Detalle de despacho"],
            "prev": "dispatch-report",
            "prev_label": "← Volver a Reporte de despachos",
            "next": "bins-report",
            "next_label": "Ver Reporte de Bins →",
            "badge": "Detalle",
            "highlights": [
                "Trazabilidad individual de registros asociados",
                "Consulta estructurada desde SQL Server",
                "Capturas con datos demo anonimizados",
            ],
        },
        {
            "id": "bins-report",
            "title": "Reporte de Bins",
            "group": "Bins",
            "category": "operational",
            "src": controlbins_view("bins-report.png"),
            "description": "Vista de trazabilidad individual de bins con validación de duplicados y exportación a Excel.",
            "flow": ["Panel principal", "Reporte de Bins"],
            "next": "seed-count",
            "next_label": "Ver Conteo de semillas →",
            "badge": "Trazabilidad",
            "highlights": [
                "100 % del control de bins digitalizado",
                "Validación de duplicados en la captura y backend",
                "Exportación de planillas a Excel",
            ],
        },
        {
            "id": "seed-count",
            "title": "Conteo de semillas",
            "group": "Semillas",
            "category": "operational",
            "src": controlbins_view("seed-count.png"),
            "description": "Módulo de consulta y clasificación de registros de conteo de semillas.",
            "flow": ["Panel principal", "Conteo de semillas", "Color por cuartel"],
            "next": "field-history",
            "next_label": "Ver Análisis Color por Cuartel →",
            "badge": "Consulta",
            "highlights": [
                "Clasificación por niveles registrados en terreno",
                "Integración con los módulos de consulta histórica",
                "Capturas sanitizadas con datos demo",
            ],
        },
        {
            "id": "timeline",
            "title": "Línea de tiempo",
            "group": "Análisis",
            "category": "operational",
            "src": controlbins_view("timeline.png"),
            "description": "Visualización temporal para revisar la distribución de información separada por año.",
            "flow": ["Panel principal", "Línea de tiempo"],
            "next": "bins-history",
            "next_label": "Explorar Históricos →",
            "badge": "Evolución anual",
            "highlights": [
                "Datos históricos separados por año",
                "Vista consolidada para análisis comparativo",
                "Consulta directa desde el panel web",
            ],
        },
        {
            "id": "bins-history",
            "title": "Histórico de Bins",
            "group": "Históricos",
            "category": "historical",
            "src": controlbins_view("bins-history.png"),
            "description": "Consulta de información histórica de bins separada por año con respaldos semanales.",
            "flow": ["Históricos", "Histórico de Bins"],
            "next": "dispatch-history",
            "next_label": "Ver Histórico de Despachos →",
            "badge": "Histórico anual",
            "highlights": [
                "Datos históricos separados por año",
                "Respaldos semanales en base de datos",
                "Consulta retrospectiva en modo lectura",
            ],
        },
        {
            "id": "dispatch-history",
            "title": "Histórico de Despachos",
            "group": "Históricos",
            "category": "historical",
            "src": controlbins_view("dispatch-history.png"),
            "description": "Consulta de despachos de periodos anteriores separados por año.",
            "flow": ["Históricos", "Histórico de Despachos", "Detalle histórico"],
            "next": "dispatch-history-detail",
            "next_label": "Ver Detalle de despacho histórico →",
            "badge": "Histórico anual",
            "highlights": [
                "Consulta de periodos cerrados por año",
                "Filtros de búsqueda histórica",
                "Enlace con el detalle histórico correspondiente",
            ],
        },
        {
            "id": "dispatch-history-detail",
            "title": "Detalle histórico de despacho",
            "group": "Históricos",
            "category": "historical",
            "src": controlbins_view("dispatch-history-detail.png"),
            "description": "Detalle de solo lectura de un despacho histórico con datos de demostración.",
            "flow": ["Histórico de despachos", "Detalle histórico"],
            "prev": "dispatch-history",
            "prev_label": "← Volver a Histórico de despachos",
            "next": "seed-history",
            "next_label": "Ver Histórico de Conteo de Semillas →",
            "badge": "Ficha histórica",
            "highlights": [
                "Vista en modo solo lectura",
                "Trazabilidad conservada por temporada",
                "Sin cifras reales de producción",
            ],
        },
        {
            "id": "seed-history",
            "title": "Histórico de Conteo de Semillas",
            "group": "Históricos",
            "category": "historical",
            "src": controlbins_view("seed-history.png"),
            "description": "Consulta histórica de conteos de semillas agrupados por periodo.",
            "flow": ["Históricos", "Histórico de Semillas"],
            "next": "field-history",
            "next_label": "Ver Color por Cuartel →",
            "badge": "Histórico anual",
            "highlights": [
                "Agrupación por periodo",
                "Consulta comparativa entre años",
                "Respaldo en SQL Server",
            ],
        },
        {
            "id": "field-history",
            "title": "Color por Cuartel",
            "group": "Análisis histórico",
            "category": "historical",
            "src": controlbins_view("field-history.png"),
            "description": "Visualización histórica por cuartel y evolución por fecha en el panel web.",
            "flow": ["Semillas / Históricos", "Color por Cuartel"],
            "next": "not-found",
            "next_label": "Ver Manejo 404 (secundario) →",
            "badge": "Visualización",
            "highlights": [
                "Consulta histórica por cuartel",
                "Línea de tiempo por fecha",
                "Datos de demostración",
            ],
        },
        {
            "id": "not-found",
            "title": "Página no encontrada",
            "group": "Manejo de error",
            "category": "secondary",
            "secondary": True,
            "src": controlbins_view("not-found.png"),
            "description": "Evidencia secundaria de manejo visual de rutas no encontradas (404) dentro del panel.",
            "flow": ["Navegación", "404 Error amigable"],
            "prev": "dashboard",
            "prev_label": "← Volver al Panel principal",
            "badge": "Navegación & UX",
            "highlights": [
                "Manejo controlado de rutas inválidas",
                "Regreso directo al panel principal",
                "Coherencia visual con el sistema",
            ],
        },
    ]

    context = {
        "title": "ControlBins · Caso de Estudio — Sebastián Espíndola",
        "system_name": "ControlBins",
        "tagline": "100 % del control de bins · App Android offline-first, API Django REST Framework y SQL Server",
        "stack": "Kotlin · SQLite/Room · Retrofit · WorkManager · Django REST Framework · SQL Server",
        "confidentiality_note": "Evidencia visual autorizada con datos demo. Por confidencialidad, no se publican cifras reales (cantidad de bins, despachos ni kilos), clientes, productores, receptores ni código fuente.",
        "screens": screens,
        "screens_json": json.dumps(screens, ensure_ascii=False),
    }
    return TemplateResponse(request, "templatesapp/controlbins_viewer.html", context)
