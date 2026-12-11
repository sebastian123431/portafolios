import json
import re
from pathlib import Path

from django.conf import settings
from django.test import TestCase
from django.urls import reverse


class PortfolioViewTests(TestCase):
    FORBIDDEN_TERMS = [
        "Fortinet",
        "OpenCV",
        "NumPy",
        "PySide6",
        "Unity",
        "Falta el PNG del retrato",
        "Cargando proyecto",
        'src="about:blank"',
        "Motor de personajes",
        "Sprite Studio",
        "100 usuarios concurrentes",
        "escribí todo el código",
        "apoyo de IA",
        "herramientas de IA",
        "Uso transparente de IA",
        "inteligencia artificial",
    ]

    def test_every_node_has_professional_content(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        bubbles = json.loads(response.context["bubbles_json"])
        self.assertGreaterEqual(len(bubbles), 7)

        for node in bubbles:
            self.assertTrue(
                node.get("content") or node.get("text") or node.get("description") or node.get("sections"),
                msg=f'El nodo "{node.get("label", node.get("id"))}" no tiene contenido.',
            )
            for child in node.get("children", []):
                self.assertTrue(
                    child.get("text") or child.get("content") or child.get("description") or child.get("sections"),
                    msg=f'El subnodo "{child.get("label")}" no tiene contenido.',
                )

    def test_home_positioning_summary_and_dual_cv_actions(self):
        response = self.client.get("/")
        bubbles = json.loads(response.context["bubbles_json"])
        profile = next(node for node in bubbles if node["id"] == "profile")

        self.assertContains(response, "Software para")
        self.assertContains(response, "operaciones reales.")
        self.assertContains(response, "Desarrollo e integración de sistemas y seguridad de aplicaciones")
        self.assertContains(response, "100 % del control de bins")
        self.assertContains(response, profile["tagline"])
        self.assertContains(response, "Explorar proyectos")
        self.assertContains(response, "Caso de seguridad")
        self.assertContains(response, "Ver ControlBins")
        self.assertContains(response, "Ver CV (PDF)")
        self.assertContains(response, "cv-sebastian-espindola.pdf")
        self.assertNotContains(response, "CV Desarrollo (PDF)")
        self.assertNotContains(response, "CV Seguridad (PDF)")
        self.assertNotContains(response, "I+D")
        self.assertNotContains(response, "Prototipos personales")
        self.assertNotContains(response, 'id="project-live-modal"')

    def test_projects_only_contain_verified_cases_with_dedicated_pages(self):
        response = self.client.get("/")
        bubbles = json.loads(response.context["bubbles_json"])
        projects = next(node for node in bubbles if node["id"] == "projects")
        ids = [child["id"] for child in projects["children"]]

        self.assertEqual(
            ids,
            [
                "seguridad-aplicaciones",
                "controlbins-case",
                "etiquetado-tiempo-real",
                "auditoria-datos",
                "continuidad-operativa",
                "contratos-agiles",
                "villa-del-chef",
            ],
        )

        seguridad = projects["children"][0]
        self.assertEqual(seguridad["actions"][0]["type"], "case-study")
        self.assertEqual(seguridad["actions"][0]["href"], reverse("seguridad_aplicaciones_study"))

        controlbins = projects["children"][1]
        self.assertEqual(controlbins["label"], "ControlBins")
        self.assertEqual(controlbins["actions"][0]["type"], "case-study")
        self.assertEqual(controlbins["actions"][0]["href"], reverse("controlbins_study"))
        self.assertEqual(len(controlbins["case_study"]["screens"]), 13)

        etiquetador = projects["children"][2]
        self.assertEqual(etiquetador["label"], "Actualización de sistema")
        self.assertEqual(etiquetador["badge"], "Caso de estudio · Producción")
        self.assertIn("C# WinForms", etiquetador["content"])
        self.assertEqual(etiquetador["actions"][0]["href"], reverse("seguridad_aplicaciones_study"))

        contratos = projects["children"][5]
        self.assertEqual(contratos["label"], "Contratos Ágiles")
        self.assertIn("no fue implementado en producción por falta de tiempo y gestión", contratos["content"].lower())
        self.assertEqual(contratos["actions"][0]["href"], reverse("contratos_agiles:login"))

        hobby = projects["children"][6]
        self.assertEqual(hobby["label"], "Villa del Chef")
        self.assertIn("Hobby", hobby["badge"])

    def test_controlbins_dedicated_study_view_and_assets(self):
        response = self.client.get(reverse("controlbins_study"))
        base_dir = Path(__file__).resolve().parents[1]
        expected_assets = [
            "login.png",
            "dashboard.png",
            "dispatch-report.png",
            "dispatch-detail.png",
            "bins-report.png",
            "seed-count.png",
            "timeline.png",
            "bins-history.png",
            "dispatch-history.png",
            "dispatch-history-detail.png",
            "seed-history.png",
            "field-history.png",
            "not-found.png",
        ]

        for filename in expected_assets:
            self.assertTrue((base_dir / "static" / "portafoliosapp" / "projects" / "controlbins" / "views" / filename).exists())

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "ControlBins")
        self.assertContains(response, "100 % del control de bins")
        self.assertContains(response, "Volver al portafolio")
        self.assertContains(response, "Caso de seguridad")
        self.assertEqual(len(response.context["screens"]), 13)

    def test_security_case_study_dedicated_view_has_required_sections_and_diagrams(self):
        response = self.client.get(reverse("seguridad_aplicaciones_study"))
        html = response.content.decode(response.charset)

        self.assertEqual(response.status_code, 200)
        for expected in [
            "Contexto",
            "Hallazgos y anomalías observadas",
            "Detecté escaneos dirigidos",
            "Decisiones de seguridad",
            "Validación: pruebas de latencia y carga",
            "Estado: validado en desarrollo vs despliegue pendiente",
            "Cómo trabajé",
            "HMAC-SHA256",
            "anti-replay",
            "path traversal",
            "password spraying",
            "1.048",
            "60/60",
            "10 clientes",
            "20 clientes simultáneos",
            "Validado",
            "bot-requests-demo.mp4",
            "bot-requests-demo-poster.png",
            "manuales de usuario",
            "bitácora técnica diaria",
            "Ver CV (PDF)",
            "cv-sebastian-espindola.pdf",
        ]:
            self.assertIn(expected, html)

        self.assertTrue((settings.BASE_DIR / "static/portafoliosapp/images/security/bot-requests-demo.mp4").is_file())
        self.assertTrue((settings.BASE_DIR / "static/portafoliosapp/images/security/bot-requests-demo-poster.png").is_file())
        self.assertGreaterEqual(html.count("<svg"), 2)

    def test_experience_timeline_and_grouped_skills_order(self):
        response = self.client.get("/")
        bubbles = json.loads(response.context["bubbles_json"])
        tech = next(node for node in bubbles if node["id"] == "tech")
        experience = next(node for node in bubbles if node["id"] == "experience")

        self.assertEqual(
            [item["label"] for item in tech["children"]],
            [
                "Seguridad de aplicaciones",
                "Backend",
                "Lenguajes",
                "Bases de datos",
                "Móvil y escritorio",
                "Pruebas",
                "Herramientas",
                "Redes",
                "Sistemas operativos",
                "Datos",
            ],
        )

        self.assertEqual(len(experience["children"]), 2)
        self.assertEqual(experience["children"][0]["label"], "Proyectos y mejoras de sistemas")
        self.assertIn("2026", experience["children"][0]["text"])
        self.assertIn("contrato por obra o faena", experience["children"][0]["text"].lower())

        self.assertEqual(experience["children"][1]["label"], "Asistente de Informática (Desarrollo de Software)")
        self.assertIn("Dic 2023 – Jul 2025", experience["children"][1]["text"])
        self.assertIn("Frutícola y Exportadora Atacama Ltda.", experience["children"][1]["text"])

        for skill in tech["children"]:
            self.assertTrue(skill.get("sections"), msg=f'La habilidad "{skill["label"]}" necesita secciones.')
            self.assertTrue(skill.get("tags"), msg=f'La habilidad "{skill["label"]}" necesita tags.')

    def test_certificates_show_per_course_detail_and_valid_evidence_assets(self):
        response = self.client.get("/")
        bubbles = json.loads(response.context["bubbles_json"])
        education = next(node for node in bubbles if node["id"] == "education")
        credentials = [node for node in education["children"] if node.get("kind") in {"certificate", "degree"}]

        expected_labels = {
            "Ingeniería en Informática",
            "Arquitectura Cloud",
            "Soporte Computacional",
            "Desarrollador Full Stack",
            "Diseño y Gestión de Base de Datos",
            "Diseño Ágil de Sistemas",
            "Innovación y Emprendimiento",
            "CCNAv7: Introduction to Networks",
            "Google AI Essentials",
        }
        self.assertEqual({credential["label"] for credential in credentials}, expected_labels)

        for course_text in [
            "Arquitectura Cloud (198 h)",
            "Desarrollador Full Stack (162 h)",
            "Soporte Computacional (126 h)",
            "Diseño y Gestión de Base de Datos (126 h)",
            "Diseño Ágil de Sistemas (126 h)",
            "Innovación y Emprendimiento (216 h)",
            "CCNAv7: Introduction to Networks",
            "Google AI Essentials",
        ]:
            self.assertIn(course_text, education["content"])

        for credential in credentials:
            evidence_url = credential["evidence"]["src"]
            self.assertIn("/static/portafoliosapp/images/certificates/", evidence_url)
            self.assertTrue((settings.BASE_DIR / evidence_url.lstrip("/")).is_file(), msg=evidence_url)

    def test_contact_exposes_both_cvs_github_whatsapp_and_direct_links(self):
        response = self.client.get("/")
        bubbles = json.loads(response.context["bubbles_json"])
        contact = next(node for node in bubbles if node["id"] == "contact")
        children = {child["label"]: child for child in contact["children"]}

        self.assertContains(response, "https://github.com/sebastian123431")
        self.assertIn("GitHub", children)
        self.assertIn("WhatsApp", children)
        self.assertIn("Currículum", children)
        self.assertEqual(children["WhatsApp"]["actions"][0]["href"], "https://wa.me/56953804158")
        self.assertEqual(children["Currículum"]["actions"][0]["href"], response.context["cv_src"])
        self.assertIn("?v=", response.context["cv_src"])
        cv_file = settings.BASE_DIR / "static/portafoliosapp/docs/cv-sebastian-espindola.pdf"
        self.assertTrue(cv_file.is_file())
        self.assertTrue(cv_file.read_bytes().startswith(b"%PDF-"))

    def test_bibliography_page_has_portrait_timeline_certificates_and_ai_disclosure(self):
        response = self.client.get("/bibliografia/")
        html = response.content.decode(response.charset)

        self.assertEqual(response.status_code, 200)
        self.assertIn("/static/portafoliosapp/images/portrait/yo.png?v=", response.context["portrait_src"])
        self.assertIn("/static/portafoliosapp/images/portrait/yo.webp?v=", response.context["portrait_webp_src"])
        self.assertTrue((settings.BASE_DIR / "static/portafoliosapp/images/portrait/yo.png").is_file())
        self.assertTrue((settings.BASE_DIR / "static/portafoliosapp/images/portrait/yo.webp").is_file())

        for expected in [
            "Cómo trabajo",
            "Línea de tiempo de experiencia",
            "Frutícola y Exportadora Atacama Ltda.",
            "Proyectos y mejoras de sistemas",
            "Asistente de Informática (Desarrollo de Software)",
            "Certificados y cursos",
            "Arquitectura Cloud",
            "Diseño y Gestión de Base de Datos",
            "Diseño Ágil de Sistemas",
            "Innovación y Emprendimiento",
            "Ver CV (PDF)",
            "cv-sebastian-espindola.pdf",
            "data-protected-portrait",
        ]:
            self.assertIn(expected, html)

    def test_no_forbidden_terms_or_removed_assets_exist_in_django_or_static_exports(self):
        base_dir = Path(__file__).resolve().parents[1]
        self.assertFalse((base_dir / "static/portafoliosapp/docs/sprite-studio.html").exists())
        self.assertFalse((base_dir / "static/portafoliosapp/docs/sprite-studio-demo.html").exists())

        django_pages = {
            "/": self.client.get("/").content.decode("utf-8"),
            "/bibliografia/": self.client.get("/bibliografia/").content.decode("utf-8"),
            "/proyectos/controlbins/": self.client.get("/proyectos/controlbins/").content.decode("utf-8"),
            "/proyectos/seguridad-aplicaciones/": self.client.get("/proyectos/seguridad-aplicaciones/").content.decode("utf-8"),
        }

        static_files = {
            "index.html": (base_dir / "index.html"),
            "bibliografia/index.html": (base_dir / "bibliografia/index.html"),
            "proyectos/controlbins/index.html": (base_dir / "proyectos/controlbins/index.html"),
            "proyectos/seguridad-aplicaciones/index.html": (base_dir / "proyectos/seguridad-aplicaciones/index.html"),
        }

        for label, html in django_pages.items():
            for term in self.FORBIDDEN_TERMS:
                self.assertNotIn(term.lower(), html.lower(), msg=f'Término prohibido "{term}" encontrado en {label}')

        for rel_path, file_path in static_files.items():
            self.assertTrue(file_path.is_file(), msg=f"Falta espejo estático {rel_path}")
            html = file_path.read_text(encoding="utf-8")
            for term in self.FORBIDDEN_TERMS:
                self.assertNotIn(term.lower(), html.lower(), msg=f'Término prohibido "{term}" encontrado en {rel_path}')
            # Ensure GitHub Pages mirrors use relative paths, never root-absolute /static/ or /proyectos/
            self.assertNotIn('"/static/', html, msg=f"Ruta absoluta /static/ en {rel_path}")
            self.assertNotIn('href="/bibliografia/"', html, msg=f"Ruta absoluta /bibliografia/ en {rel_path}")
            self.assertNotIn('href="/proyectos/', html, msg=f"Ruta absoluta /proyectos/ en {rel_path}")
            self.assertNotIn("csrfmiddlewaretoken", html, msg=f"Token CSRF estático en {rel_path}")

    def test_frontend_scripts_preserve_responsive_and_portrait_guards(self):
        base_dir = Path(__file__).resolve().parents[1]
        main_script = (base_dir / "static/portafoliosapp/js/main.js").read_text(encoding="utf-8")
        styles = (base_dir / "static/portafoliosapp/css/style.css").read_text(encoding="utf-8")
        portrait_script = (base_dir / "static/portafoliosapp/DigitalPortrait/DigitalPortrait.js").read_text(encoding="utf-8")

        self.assertIn("data-case-study-link", main_script)
        self.assertIn("cv-documents-stack", main_script)
        self.assertIn("Seguridad de aplicaciones", main_script)
        self.assertIn("shouldFreezeForZoom", main_script)
        self.assertIn("function isLandscapeHandset(viewport)", main_script)
        self.assertNotIn("sprite-demo-panel", main_script)
        self.assertNotIn("sprite-demo-panel", styles)
        self.assertIn("if (!image.complete)", portrait_script)
        self.assertIn("if (!image.naturalWidth", portrait_script)
        self.assertIn("function protectPortrait(root)", portrait_script)

    def test_static_export_internal_links_resolve_to_existing_targets(self):
        base_dir = Path(__file__).resolve().parents[1]
        pages = [
            base_dir / "index.html",
            base_dir / "bibliografia/index.html",
            base_dir / "proyectos/controlbins/index.html",
            base_dir / "proyectos/seguridad-aplicaciones/index.html",
        ]
        for page in pages:
            html = page.read_text(encoding="utf-8")
            for match in re.finditer(r'(?:href|src|srcset|poster)="([^"]+)"', html):
                url = match.group(1)
                if url.startswith(("http://", "https://", "mailto:", "tel:", "#", "data:")):
                    continue
                clean = url.split("?")[0].split("#")[0]
                if not clean:
                    continue
                target = (page.parent / clean).resolve()
                if target.is_dir():
                    target = target / "index.html"
                self.assertTrue(
                    target.exists(),
                    msg=f"Enlace roto en {page.relative_to(base_dir)}: {url} -> {target}",
                )
