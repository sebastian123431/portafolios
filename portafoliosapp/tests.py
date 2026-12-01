import json
from pathlib import Path

from django.conf import settings
from django.test import TestCase
from django.urls import reverse


class PortfolioViewTests(TestCase):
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

    def test_positioning_and_main_actions_are_not_duplicated(self):
        response = self.client.get("/")
        bubbles = json.loads(response.context["bubbles_json"])
        profile = next(node for node in bubbles if node["id"] == "profile")

        self.assertContains(response, "Ingeniero en Informática | Desarrollo e integración de sistemas")
        self.assertContains(response, "Desarrollo de software, análisis de datos, automatización e infraestructura.")
        self.assertContains(response, profile["tagline"])
        self.assertContains(response, "Python · Django · C# · Kotlin · SQL Server")
        self.assertNotContains(response, 'class="quick-actions"')
        self.assertContains(response, "Explorar proyectos")
        self.assertNotContains(response, 'data-node-target="github"')

    def test_controlbins_is_featured_as_main_case(self):
        response = self.client.get("/")
        bubbles = json.loads(response.context["bubbles_json"])
        projects = next(node for node in bubbles if node["id"] == "projects")
        self.assertFalse(any(node.get("id") == "controlbins" for node in bubbles))
        case = projects["children"][0]

        self.assertEqual(case["label"], "ControlBins")
        self.assertEqual(case["badge"], "Proyecto empresarial")
        self.assertIn("panel web", case["content"])
        self.assertIn("panel web de consulta", case["sections"][3]["items"][0])
        self.assertIn("Offline-first", case["tags"])
        self.assertEqual(
            case["architecture"],
            ["Android Kotlin", "SQLite offline", "Django REST API", "SQL Server", "Reportes operativos"],
        )
        self.assertEqual(case["gallery"], [])
        self.assertEqual(case["actions"][0]["type"], "case-study")
        self.assertEqual(case["actions"][0]["label"], "Explorar funcionamiento")
        self.assertIn("case_study", case)
        self.assertEqual(len(case["case_study"]["screens"]), 13)
        self.assertIn("/static/portafoliosapp/projects/controlbins/views/dashboard.png?v=", case["case_study"]["screens"][1]["src"])
        self.assertEqual(case["case_study"]["screens"][2]["next"], "dispatch-detail")
        self.assertEqual(case["case_study"]["screens"][8]["next"], "dispatch-history-detail")
        self.assertIn("simulation", case)
        self.assertEqual(case["simulation"]["steps"][2]["label"], "Guardado sin conexión")
        self.assertIn("SQLite/Room", case["simulation"]["steps"][2]["detail"])
        self.assertEqual(case["simulation"]["title"], "Flujo real de sincronización")

    def test_controlbins_case_study_assets_and_modal_runtime_exist(self):
        response = self.client.get("/")
        base_dir = Path(__file__).resolve().parents[1]
        script = (base_dir / "static" / "portafoliosapp" / "js" / "main.js").read_text(encoding="utf-8")
        styles = (base_dir / "static" / "portafoliosapp" / "css" / "style.css").read_text(encoding="utf-8")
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

        self.assertContains(response, "Explorar funcionamiento")
        self.assertIn("data-controlbins-study", script)
        self.assertIn("openControlBinsCaseStudy", script)
        self.assertIn("renderControlBinsDashboard", script)
        self.assertIn("cb-flow-runner", script)
        self.assertIn(".cb-case-study", styles)
        self.assertIn(".cb-dashboard", styles)
        self.assertIn(".project-live-modal.is-case-study", styles)
        self.assertNotIn("codigo fuente", script.lower())

    def test_controlbins_study_view_and_iframe_route(self):
        response = self.client.get(reverse("controlbins_study"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "ControlBins")
        self.assertContains(response, "Flujo Funcional del Ecosistema")
        self.assertContains(response, "Captura en Terreno")
        self.assertContains(response, "Dashboard Web")
        self.assertContains(response, "Reporte de despachos")
        self.assertContains(response, "Detalle de despacho")
        self.assertContains(response, "Reporte de Bins")
        self.assertContains(response, "Conteo de semillas")
        self.assertContains(response, "Color por Cuartel")
        self.assertContains(response, "Línea de tiempo")
        self.assertContains(response, "Histórico de Bins")
        self.assertContains(response, "Histórico de Despachos")
        self.assertContains(response, "Histórico de Semillas")
        self.assertEqual(len(response.context["screens"]), 13)

        home_response = self.client.get("/")
        bubbles = json.loads(home_response.context["bubbles_json"])
        projects = next(node for node in bubbles if node["id"] == "projects")
        controlbins = projects["children"][0]
        self.assertEqual(controlbins["actions"][0]["href"], reverse("controlbins_study"))

    def test_contratos_agiles_is_embedded_as_enterprise_project(self):
        response = self.client.get("/")
        bubbles = json.loads(response.context["bubbles_json"])
        projects = next(node for node in bubbles if node["id"] == "projects")
        case = next(child for child in projects["children"] if child.get("id") == "contratos-agiles")
        action = case["actions"][0]

        self.assertEqual(case["label"], "Contratos Ágiles")
        self.assertEqual(case["badge"], "Proyecto empresarial")
        self.assertIn("Proyecto empresarial", case["minuta"]["title"])
        self.assertIn("Django", case["architecture"])
        self.assertEqual(action["type"], "live-demo")
        self.assertEqual(action["href"], reverse("contratos_agiles:login"))
        self.assertNotIn("localhost", action["href"])
        self.assertEqual(settings.X_FRAME_OPTIONS, "SAMEORIGIN")

    def test_project_live_viewer_uses_accessible_same_page_iframe(self):
        response = self.client.get("/")
        base_dir = Path(__file__).resolve().parents[1]
        script = (base_dir / "static" / "portafoliosapp" / "js" / "main.js").read_text(encoding="utf-8")
        styles = (base_dir / "static" / "portafoliosapp" / "css" / "style.css").read_text(encoding="utf-8")

        self.assertContains(response, 'id="project-live-modal"')
        self.assertContains(response, 'role="dialog"')
        self.assertContains(response, 'aria-modal="true"')
        self.assertContains(response, 'id="project-live-frame"')
        self.assertContains(response, 'src="about:blank"')
        self.assertIn("data-project-live", script)
        self.assertIn("openProjectLiveViewer", script)
        self.assertIn("closeProjectLiveViewer", script)
        self.assertIn('projectLiveFrame.src = "about:blank"', script)
        self.assertIn("project-live-open", script)
        self.assertIn(".project-live-modal", styles)
        self.assertIn("@media (max-width: 700px)", styles)

    def test_experience_and_skills_are_grouped(self):
        response = self.client.get("/")
        bubbles = json.loads(response.context["bubbles_json"])
        tech = next(node for node in bubbles if node["id"] == "tech")
        experience = next(node for node in bubbles if node["id"] == "experience")
        job = experience["children"][0]

        self.assertEqual(
            [item["label"] for item in tech["children"]],
            ["Backend", "Frontend", "Full Stack", "Mobile", "Datos", "Herramientas", "Infraestructura", "Escritorio", "Integración", "Análisis y QA", "Investigación"],
        )
        self.assertEqual([section["heading"] for section in job["sections"]], ["Desarrollo de software", "Soporte e infraestructura"])
        for skill in tech["children"]:
            self.assertTrue(skill.get("sections"), msg=f'La habilidad "{skill["label"]}" necesita secciones descriptivas.')
            self.assertTrue(skill.get("tags"), msg=f'La habilidad "{skill["label"]}" necesita tags técnicos.')
            self.assertGreater(len(skill["text"]), 80)

    def test_leaf_nodes_keep_description_even_with_sections(self):
        base_dir = Path(__file__).resolve().parents[1]
        script = (base_dir / "static" / "portafoliosapp" / "js" / "main.js").read_text(encoding="utf-8")

        self.assertIn("const valueHTML = leafDescription && !items.length", script)
        self.assertNotIn("leafDescription && !items.length && !data.sections", script)

    def test_certificates_have_professional_context_and_evidence_slots(self):
        response = self.client.get("/")
        bubbles = json.loads(response.context["bubbles_json"])
        education = next(node for node in bubbles if node["id"] == "education")
        credentials = [node for node in education["children"] if node.get("kind") in {"certificate", "degree"}]

        expected_labels = {
            "Diseño y Gestión de Base de Datos",
            "Diseño Ágil de Sistemas",
            "Innovación y Emprendimiento",
        }
        self.assertLessEqual(expected_labels, {credential["label"] for credential in credentials})
        for credential in credentials:
            self.assertIn("issuer", credential)
            self.assertIn("date", credential)
            self.assertIn("evidence", credential)
            evidence_url = credential["evidence"]["src"]
            self.assertIn("/static/portafoliosapp/images/certificates/", evidence_url)
            self.assertTrue((settings.BASE_DIR / evidence_url.lstrip("/")).is_file(), msg=evidence_url)
            self.assertTrue(credential.get("text"))
            self.assertLessEqual({"Qué acredita", "Valor profesional"}, {section["heading"] for section in credential["sections"]})

    def test_route_requests_location_only_from_education_action(self):
        response = self.client.get("/")
        bubbles = json.loads(response.context["bubbles_json"])
        education = next(node for node in bubbles if node["id"] == "education")
        campus = education["children"][0]

        self.assertTrue(campus["route"])
        self.assertIn("route_destination_lat", campus)
        self.assertIn("route_destination_lng", campus)
        self.assertIn("route_fallback_origin_lat", campus)
        self.assertIn("route_fallback_origin_lng", campus)
        self.assertIn("La ruta se calcula solo si el visitante decide compartir su ubicación.", campus["text"])

    def test_certificate_image_viewer_supports_zoom_controls(self):
        base_dir = Path(__file__).resolve().parents[1]
        script = (base_dir / "static" / "portafoliosapp" / "js" / "main.js").read_text(encoding="utf-8")
        styles = (base_dir / "static" / "portafoliosapp" / "css" / "style.css").read_text(encoding="utf-8")

        self.assertIn("data-image-preview", script)
        self.assertIn('data-image-zoom="in"', script)
        self.assertIn('data-image-zoom="out"', script)
        self.assertIn("handleImageWheel", script)
        self.assertIn("handleImageDoubleClick", script)
        self.assertIn("handleImageTouchMove", script)
        self.assertIn(".image-viewport.is-zoomed", styles)

    def test_mobile_layout_reserves_space_for_detail_panel(self):
        base_dir = Path(__file__).resolve().parents[1]
        script = (base_dir / "static" / "portafoliosapp" / "js" / "main.js").read_text(encoding="utf-8")
        styles = (base_dir / "static" / "portafoliosapp" / "css" / "style.css").read_text(encoding="utf-8")

        self.assertIn("--mobile-panel-height", styles)
        self.assertIn("body.panel-open .bubble-scene", styles)
        self.assertIn("body.panel-collapsed .bubble-scene", styles)
        self.assertIn("body.panel-open .bubble", styles)
        self.assertIn("panel-collapsed", script)
        self.assertIn('!document.body.classList.contains("panel-collapsed")', script)
        self.assertIn("function isPanelExpanded", script)
        self.assertIn("phone && panelOpen", script)
        self.assertIn("function solidifyLayout", script)
        self.assertIn("parentObstacle", script)
        self.assertIn("function mobilePortraitChildrenPoints", script)
        self.assertIn("function childrenParentY", script)
        self.assertIn("--module-parent-size", styles)
        self.assertIn("height: calc(var(--viewport-height, 100svh) - var(--mobile-panel-height) - 0.75rem)", styles)
        self.assertIn("body.panel-open .bubble.child.module-child .level-tag", styles)
        self.assertIn("body.panel-collapsed .bubble.child.module-child .level-tag", styles)

    def test_home_nodes_keep_readable_labels_on_tablet_layout(self):
        base_dir = Path(__file__).resolve().parents[1]
        script = (base_dir / "static" / "portafoliosapp" / "js" / "main.js").read_text(encoding="utf-8")
        styles = (base_dir / "static" / "portafoliosapp" / "css" / "style.css").read_text(encoding="utf-8")

        self.assertIn("text-wrap: balance", styles)
        self.assertIn("max-width: calc(var(--bubble-size) * 0.76)", styles)
        self.assertIn("landscape ? Math.min(rect.width * 0.35, 285)", script)
        self.assertNotIn("-webkit-line-clamp: 2;\n}", styles[styles.find(".bubble .label"):styles.find(".bubble .micro")])

    def test_phone_landscape_reflows_after_rotation(self):
        response = self.client.get("/")
        base_dir = Path(__file__).resolve().parents[1]
        script = (base_dir / "static" / "portafoliosapp" / "js" / "main.js").read_text(encoding="utf-8")
        styles = (base_dir / "static" / "portafoliosapp" / "css" / "style.css").read_text(encoding="utf-8")

        self.assertIn("function isLandscapeHandset(viewport)", script)
        self.assertIn("viewport.height <= 560", script)
        self.assertIn('window.addEventListener("orientationchange", stabilizeAfterOrientationChange)', script)
        self.assertIn("grid-template-columns: minmax(10rem, 1.05fr)", styles)
        self.assertIn("grid-template-columns: minmax(9.5rem, 27vw) minmax(0, 1fr)", styles)
        self.assertIn("height: calc(max(var(--viewport-height, 100svh), 22rem) - 4.7rem) !important", styles)
        self.assertIn("body.home-level .intro-summary", styles)
        self.assertIn("grid-template-columns: 1.65rem minmax(0, 1fr)", styles)
        self.assertRegex(
            styles, r"body\.home-level \.bubble\.primary \.micro\s*\{\s*grid-column: 2;[^}]*-webkit-line-clamp: 3;"
        )
        self.assertRegex(
            styles, r"body\.home-level \.bubble\.primary \.label\s*\{\s*grid-column: 2;[^}]*visibility: visible;"
        )
        self.assertIn("top: 4.05rem", styles)
        self.assertIn("padding: clamp(0.6rem, 1.5vh, 0.9rem) 0.72rem", styles)
        self.assertIn("/static/portafoliosapp/css/style.css?v=", response.context["site_css_src"])
        self.assertIn("/static/portafoliosapp/js/main.js?v=", response.context["site_js_src"])

    def test_portfolio_uses_custom_green_alien_tech_theme(self):
        base_dir = Path(__file__).resolve().parents[1]
        script = (base_dir / "static" / "portafoliosapp" / "js" / "main.js").read_text(encoding="utf-8")
        styles = (base_dir / "static" / "portafoliosapp" / "css" / "style.css").read_text(encoding="utf-8")
        bio_styles = (base_dir / "static" / "portafoliosapp" / "DigitalPortrait" / "DigitalPortrait.css").read_text(encoding="utf-8")

        self.assertIn("--green: #39ff14", styles)
        self.assertIn("--omni-core: #9dff2f", styles)
        self.assertIn("--rex-orange: #ff8a1c", styles)
        self.assertIn("--rex-blue: #00e6ff", styles)
        self.assertIn("conic-gradient(from 45deg", styles)
        self.assertIn("border-radius: 0.75rem", styles[styles.find(".bubble .icon"):styles.find(".bubble .node-image")])
        self.assertIn("--accent-color: #39ff14", bio_styles)
        self.assertIn("--rex-orange: #ff8a1c", bio_styles)
        self.assertIn("255, 138, 28", script)
        self.assertIn("0, 230, 255", script)

    def test_child_module_nodes_use_readable_compact_sizing(self):
        base_dir = Path(__file__).resolve().parents[1]
        script = (base_dir / "static" / "portafoliosapp" / "js" / "main.js").read_text(encoding="utf-8")
        styles = (base_dir / "static" / "portafoliosapp" / "css" / "style.css").read_text(encoding="utf-8")
        module_block = styles[styles.find(".bubble.child.module-child .bubble-content"):styles.find(".detail-panel")]

        self.assertIn('variant.includes("module-child")', script)
        self.assertIn('styles.getPropertyValue("--module-child-size")', script)
        self.assertIn("display: none", module_block)
        self.assertIn("clamp(4.8rem", styles)
        self.assertIn("clamp(4.2rem", styles)
        self.assertIn('document.body.classList.toggle("sparse-module", children.length <= 2)', script)
        self.assertIn("body.sparse-module .bubble.child.module-child .icon", styles)
        self.assertIn("overflow-wrap: normal", styles)

    def test_compact_nodes_do_not_truncate_labels_with_ellipsis(self):
        base_dir = Path(__file__).resolve().parents[1]
        script = (base_dir / "static" / "portafoliosapp" / "js" / "main.js").read_text(encoding="utf-8")
        styles = (base_dir / "static" / "portafoliosapp" / "css" / "style.css").read_text(encoding="utf-8")
        mobile_block = styles[styles.find("@media (max-width: 520px)"):styles.find("@media (max-height: 430px)")]

        self.assertIn("const compactNodeLabels", script)
        self.assertIn('"Infraestructura": ["Infraestructura"]', script)
        self.assertIn('"Habilidades técnicas": ["Habilidades", "técnicas"]', script)
        self.assertIn('"Asistente de Informática": ["Asistente", "de Informática"]', script)
        self.assertIn('"CCNAv7: Introduction to Networks": ["CCNAv7:", "Introduction", "to Networks"]', script)
        self.assertIn("nodeLabelHTML(data, variant)", script)
        self.assertIn("overflow-wrap: anywhere", mobile_block)
        self.assertNotIn("text-overflow: ellipsis", mobile_block)

    def test_layout_freezes_during_browser_or_phone_zoom(self):
        base_dir = Path(__file__).resolve().parents[1]
        script = (base_dir / "static" / "portafoliosapp" / "js" / "main.js").read_text(encoding="utf-8")

        self.assertIn("layoutViewport", script)
        self.assertIn("shouldFreezeForZoom", script)
        self.assertIn("window.visualViewport?.scale", script)
        self.assertIn("viewport:zoom-freeze", script)
        self.assertIn("if (!refreshLayoutViewport())", script)

    def test_animation_runtime_has_performance_guards(self):
        base_dir = Path(__file__).resolve().parents[1]
        main_script = (base_dir / "static" / "portafoliosapp" / "js" / "main.js").read_text(encoding="utf-8")
        portrait_script = (base_dir / "static" / "portafoliosapp" / "DigitalPortrait" / "DigitalPortrait.js").read_text(encoding="utf-8")
        graph_generator = (base_dir / "static" / "portafoliosapp" / "DigitalPortrait" / "graphGenerator.js").read_text(encoding="utf-8")
        graph_renderer = (base_dir / "static" / "portafoliosapp" / "DigitalPortrait" / "graphRenderer.js").read_text(encoding="utf-8")
        image_sampler = (base_dir / "static" / "portafoliosapp" / "DigitalPortrait" / "imageSampler.js").read_text(encoding="utf-8")

        self.assertIn("const enableLayoutLogs = false", main_script)
        self.assertIn("IntersectionObserver", portrait_script)
        self.assertIn("normalizeProgress", portrait_script)
        self.assertIn("progress >= 0.965 ? 1", portrait_script)
        self.assertIn("profile.fps", portrait_script)
        self.assertIn("maxNodes: mobile ? (constrained ? 190 : 280)", portrait_script)
        self.assertIn("cancelAnimationFrame(frameId)", portrait_script)
        self.assertIn('"(prefers-reduced-motion: reduce)"', portrait_script)
        self.assertIn("detectEdges(imageData, width, height)", image_sampler)
        self.assertIn('type === "face-surface"', graph_generator)
        self.assertIn("const buckets = new Map()", graph_generator)
        self.assertIn("bucketSize = connectionDistance", graph_generator)
        self.assertIn("refreshColors", graph_renderer)
        self.assertIn("faceSurface", graph_renderer)

    def test_github_whatsapp_and_cv_are_visible(self):
        response = self.client.get("/")
        bubbles = json.loads(response.context["bubbles_json"])
        contact = next(node for node in bubbles if node["id"] == "contact")
        labels = [child["label"] for child in contact["children"]]

        self.assertContains(response, "https://github.com/sebastian123431")
        self.assertIn("GitHub", labels)
        self.assertIn("Currículum", labels)
        self.assertIn("WhatsApp", labels)
        children = {child["label"]: child for child in contact["children"]}
        self.assertEqual(contact["actions"], [children["Email"]["actions"][0], children["Teléfono"]["actions"][0]])
        self.assertEqual(contact["actions"][0]["href"], f'mailto:{response.context["contact"]["email"]}')
        phone = response.context["contact"]["phone"].replace(" ", "")
        self.assertEqual(contact["actions"][1]["href"], f"tel:{phone}")
        self.assertEqual(children["Currículum"]["actions"][0]["href"], response.context["cv_src"])
        self.assertIn("?v=", response.context["cv_src"])
        whatsapp = next(child for child in contact["children"] if child["label"] == "WhatsApp")
        self.assertEqual(whatsapp["actions"][0]["href"], "https://wa.me/56953804158")
        self.assertContains(response, "Ver CV")
        self.assertTrue((settings.BASE_DIR / "static/portafoliosapp/docs/cv-sebastian-espindola.pdf").is_file())

    def test_recent_projects_are_present_with_honest_status(self):
        response = self.client.get("/")
        bubbles = json.loads(response.context["bubbles_json"])
        projects = next(node for node in bubbles if node["id"] == "projects")
        ids = {child.get("id") for child in projects["children"]}
        self.assertLessEqual({"modernizacion-industrial", "auditoria-datos", "continuidad-operativa", "villa-del-chef", "motor-personajes"}, ids)
        self.assertNotIn("clientflow", ids)
        self.assertContains(response, "Comprender el problema es tan importante como desarrollar la solución.")

    def test_sprite_studio_personal_case(self):
        response = self.client.get("/")
        bubbles = json.loads(response.context["bubbles_json"])
        projects = next(n for n in bubbles if n["id"] == "projects")
        sprite = next(n for n in projects["children"] if n.get("id") == "motor-personajes")
        self.assertIn("Proyecto personal", sprite["badge"])
        self.assertGreaterEqual(len(sprite["sections"]), 7)
        self.assertIn("sprite-studio-demo.html", sprite["demoUrl"])
        self.assertTrue((settings.BASE_DIR / "static/portafoliosapp/docs/sprite-studio.html").is_file())
        self.assertTrue((settings.BASE_DIR / "static/portafoliosapp/docs/sprite-studio-demo.html").is_file())

    def test_editorial_redesign_preserves_cv_and_navigation(self):
        response = self.client.get("/")
        self.assertContains(response, 'class="secondary-action cv-entry"')
        self.assertContains(response, "cv-sebastian-espindola.pdf")
        self.assertContains(response, "editorial-index")
        script = (settings.BASE_DIR / "static/portafoliosapp/js/main.js").read_text(encoding="utf-8")
        self.assertIn("data-detail-back", script)
        self.assertIn("cv-document", script)
        self.assertIn("Descargar PDF", script)

    def test_profile_panel_links_to_bibliography(self):
        response = self.client.get("/")
        bubbles = json.loads(response.context["bubbles_json"])
        profile = next(node for node in bubbles if node["id"] == "profile")

        self.assertIn("actions", profile)
        self.assertEqual(profile["actions"][0]["href"], "/bibliografia/")
        self.assertIn("perfil", profile["actions"][0]["label"].lower())

    def test_home_uses_organized_center_profile(self):
        response = self.client.get("/")
        bubbles = json.loads(response.context["bubbles_json"])
        profile = next(node for node in bubbles if node["id"] == "profile")
        base_dir = Path(__file__).resolve().parents[1]
        script = (base_dir / "static" / "portafoliosapp" / "js" / "main.js").read_text(encoding="utf-8")
        styles = (base_dir / "static" / "portafoliosapp" / "css" / "style.css").read_text(encoding="utf-8")

        self.assertNotIn("image", profile)
        self.assertEqual(profile["name"], "Sebastián Espíndola")
        self.assertIn("Python", profile["stats"])
        self.assertIn("portfolio-map-grid", script)
        self.assertIn('document.body.classList.add("home-level")', script)
        self.assertIn("body.home-level .bubble.center", styles)
        self.assertIn(".center-name", styles)
        self.assertIn(".center-title", styles)
        self.assertIn(".center-subtitle", styles)
        self.assertIn(".center-tagline", styles)
        self.assertIn(".stat-chip", styles)

    def test_bibliography_portrait_uses_versioned_static_url(self):
        response = self.client.get("/bibliografia/")

        self.assertEqual(response.status_code, 200)
        self.assertIn("portrait_src", response.context)
        self.assertIn("/static/portafoliosapp/images/portrait/yo.png?v=", response.context["portrait_src"])
        self.assertIn("/static/portafoliosapp/images/portrait/yo.webp?v=", response.context["portrait_webp_src"])
        self.assertIn("/static/portafoliosapp/DigitalPortrait/DigitalPortrait.css?v=", response.context["bio_css_src"])
        self.assertIn("/static/portafoliosapp/DigitalPortrait/DigitalPortrait.js?v=", response.context["bio_js_src"])
        static_page = Path(__file__).resolve().parents[1] / "bibliografia" / "index.html"
        for html in (response.content.decode(response.charset), static_page.read_text(encoding="utf-8")):
            self.assertIn('<script type="module"', html)
            self.assertIn('type="image/webp"', html)
            self.assertNotIn("opencv.js", html)
            self.assertNotIn("anime.min.js", html)
        self.assertContains(response, "data-protected-portrait")
        self.assertContains(response, 'class="portrait-guard"')
        self.assertContains(response, 'draggable="false"')
        self.assertContains(response, "Disponible para nuevos desafíos")
        self.assertContains(response, "https://github.com/sebastian123431")
        self.assertContains(response, "https://linkedin.com/in/sebastian-espindola-46a521334")

    def test_bibliography_is_single_cover_layout(self):
        response = self.client.get("/bibliografia/")
        base_dir = Path(__file__).resolve().parents[1]
        styles = (base_dir / "static" / "portafoliosapp" / "DigitalPortrait" / "DigitalPortrait.css").read_text(encoding="utf-8")

        self.assertContains(response, 'class="bio-summary"')
        self.assertNotContains(response, 'class="bio-content"')
        self.assertIn("overflow: hidden", styles[styles.find("body {"):styles.find("body,")])
        self.assertIn("min-height: 100dvh", styles)
        self.assertIn("--bio-text: #f8f1ed", styles)
        self.assertIn("--brand-scarlet: #d72638", styles)
        self.assertIn("--brand-silver: #c7cdd3", styles)
        self.assertIn(".bio-proof", styles)
        self.assertIn("overflow-y: auto", styles)
        self.assertIn("inset: -1.5% -3% 0 1%", styles)
        self.assertIn("-webkit-touch-callout: none", styles)
        self.assertIn("touch-action: pan-y", styles)

        portrait_script = (base_dir / "static" / "portafoliosapp" / "DigitalPortrait" / "DigitalPortrait.js").read_text(encoding="utf-8")
        self.assertIn("function protectPortrait(root)", portrait_script)
        self.assertIn('protectedArea.addEventListener("contextmenu"', portrait_script)
        self.assertIn('protectedArea.addEventListener("dragstart"', portrait_script)
