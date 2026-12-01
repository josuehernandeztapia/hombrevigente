#!/usr/bin/env python3
"""
Radar de avances del Pulso (newsletter/radar.py) — sin red.

Qué protege:
  1. Precisión: el buscador de ClinicalTrials.gov tokeniza "Yamanaka"/"ER-100"
     y devolvía psoriasis y cardiología; el filtro `must` debe tirarlos y dejar
     pasar el ensayo real (ER-100, Life Biosciences).
  2. Señal vs ruido: una actualización administrativa no es noticia; registro
     nuevo, resultados y detención sí.
  3. Contrato editorial: el radar es para el editor. Nada de su salida puede
     colarse al número aunque alguien lo pase a draft_compose como candidatos.
  4. Falla visible: si el paso del radar falló, el correo lo dice.

Run: python -m pytest rag-bot/test_newsletter_radar.py -q
"""
import datetime as dt
import sys
import tempfile
import types
import unittest
from pathlib import Path

NEWSLETTER = Path(__file__).resolve().parent.parent / "newsletter"
KB_LONGEVITY = Path(__file__).resolve().parent / "knowledge_base" / "longevity"
sys.path.insert(0, str(NEWSLETTER))

# CI de rag-bot no instala pyyaml; draft_compose/approval lo importan arriba
# pero las funciones probadas aquí no lo usan.
try:  # pragma: no cover
    import yaml  # noqa: F401
except ImportError:  # pragma: no cover
    sys.modules["yaml"] = types.ModuleType("yaml")

import radar  # noqa: E402

SINCE = dt.date(2026, 11, 16)


def _study(nct="NCT00000001", title="", status="RECRUITING", first="2020-01-01",
           updated="2026-11-20", results=None, completed=None, interventions=()):
    sm = {
        "overallStatus": status,
        "studyFirstPostDateStruct": {"date": first},
        "lastUpdatePostDateStruct": {"date": updated},
    }
    if results:
        sm["resultsFirstPostDateStruct"] = {"date": results}
    if completed:
        sm["completionDateStruct"] = {"date": completed}
    return {
        "protocolSection": {
            "identificationModule": {"nctId": nct, "briefTitle": title},
            "statusModule": sm,
            "sponsorCollaboratorsModule": {"leadSponsor": {"name": "Sponsor"}},
            "designModule": {"phases": ["PHASE1"]},
            "armsInterventionsModule": {"interventions": [{"name": n} for n in interventions]},
        }
    }


class TestTrialPrecision(unittest.TestCase):
    MUST = radar.RADAR_TOPICS["reprogramacion_parcial"]["must"]

    def test_er100_pasa(self):
        st = _study(title="Evaluating ER-100 for Safety in People With Glaucoma")
        self.assertTrue(radar.trial_matches(st, self.MUST))

    def test_ruido_del_buscador_no_pasa(self):
        for t in ("Continuation Study of Zasocitinib in Adults With Psoriatic Arthritis",
                  "Assessing the Impact of Muvalaplin on Major Cardiovascular Events",
                  "Epigenetic Reprogramming of Neutrophils in Lung Diseases"):
            self.assertFalse(radar.trial_matches(_study(title=t), self.MUST), t)

    def test_intervencion_cuenta(self):
        st = _study(title="Optic neuropathy study", interventions=["OSKM partial reprogramming vector"])
        self.assertTrue(radar.trial_matches(st, self.MUST))


class TestTrialSignal(unittest.TestCase):
    def test_actualizacion_administrativa_es_ruido(self):
        self.assertIsNone(radar.trial_signal(_study(), SINCE))

    def test_registro_nuevo(self):
        self.assertEqual(radar.trial_signal(_study(first="2026-11-20"), SINCE), "nuevo")

    def test_resultados_ganan(self):
        st = _study(first="2026-11-20", results="2026-11-25", status="COMPLETED")
        self.assertEqual(radar.trial_signal(st, SINCE), "resultados")

    def test_detenido_reciente(self):
        # Pelacarsen real: paró 2026-10-25, registro editado 2026-11-27.
        st = _study(status="TERMINATED", completed="2026-10-25", updated="2026-11-27")
        st["protocolSection"]["statusModule"]["completionDateStruct"]["type"] = "ACTUAL"
        self.assertEqual(radar.trial_signal(st, SINCE), "detenido")

    def test_terminado_viejo_con_edicion_administrativa_no(self):
        """Codex #137: lastUpdatePost fecha la edición, no el paro."""
        st = _study(status="TERMINATED", completed="2019-05-01", updated="2026-11-20")
        st["protocolSection"]["statusModule"]["completionDateStruct"]["type"] = "ACTUAL"
        self.assertIsNone(radar.trial_signal(st, SINCE))

    def test_terminado_sin_fecha_actual_no(self):
        st = _study(status="TERMINATED", completed="2026-11-01", updated="2026-11-20")
        st["protocolSection"]["statusModule"]["completionDateStruct"]["type"] = "ANTICIPATED"
        self.assertIsNone(radar.trial_signal(st, SINCE))
        self.assertIsNone(radar.trial_signal(_study(status="SUSPENDED"), SINCE))

    def test_completado_reciente_vs_viejo(self):
        self.assertEqual(
            radar.trial_signal(_study(status="COMPLETED", completed="2026-09"), SINCE), "completado")
        self.assertIsNone(radar.trial_signal(_study(status="COMPLETED", completed="2021-03"), SINCE))

    def test_fecha_solo_mes(self):
        self.assertEqual(radar._date("2026-09"), dt.date(2026, 9, 1))
        self.assertIsNone(radar._date("basura"))


class TestPaginacion(unittest.TestCase):
    def test_sigue_next_page_token(self):
        """Codex #137: una señal en la página 2 no debe perderse."""
        from unittest.mock import patch

        pages = {
            None: {"studies": [_study(nct="NCT1", title="ruido")], "nextPageToken": "p2"},
            "p2": {"studies": [_study(nct="NCT2", title="Evaluating ER-100", first="2026-11-20")]},
        }
        seen = []

        class _R:
            def __init__(self, d):
                self._d = d

            def json(self):
                return self._d

        def fake_get(url, params=None, tries=2):
            seen.append(params.get("pageToken"))
            return _R(pages[params.get("pageToken")])

        cfg = radar.RADAR_TOPICS["reprogramacion_parcial"]
        with patch.object(radar, "_get", fake_get), patch.object(radar.time, "sleep"):
            out = radar.fetch_trials(cfg, SINCE, 3)
        self.assertEqual(seen, [None, "p2"])
        self.assertEqual([i["id"] for i in out], ["NCT2"])


class TestPreprints(unittest.TestCase):
    ANCH = radar.RADAR_TOPICS["reprogramacion_parcial"]["anchors"]

    def test_tema_en_titulo_puntua(self):
        it = {"title": "Partial reprogramming reveals lineage-specific uncoupling", "server": "bioRxiv"}
        self.assertGreaterEqual(radar.preprint_score(it, self.ANCH), 3)

    def test_otro_reprogramming_no(self):
        for t in ("HPV-Associated Epigenetic Reprogramming in Oropharyngeal Carcinoma",
                  "Lifespan Analysis of the Lung Epithelium Reveals Inflammatory Reprogramming"):
            self.assertLess(radar.preprint_score({"title": t, "server": "bioRxiv"}, self.ANCH), 3, t)

    def test_preprint_item_limpia_y_enlaza(self):
        it = radar.preprint_item({"id": "PPR1", "title": "Dietary X in <i>C. elegans</i>.",
                                  "doi": "10.1/abc", "bookOrReportDetails": {"publisher": "bioRxiv"}})
        self.assertEqual(it["title"], "Dietary X in C. elegans")
        self.assertEqual(it["link"], "https://doi.org/10.1/abc")


class TestContratoEditorial(unittest.TestCase):
    def _render(self):
        sections = {
            "reprogramacion_parcial": {
                "label": "Reprogramación parcial", "monografia": "07_reprogramacion_celular.md",
                "ensayos": [radar.trial_item(_study(nct="NCT07290244", title="Evaluating ER-100",
                                                    first="2026-11-20"), "nuevo")],
                "preprints": [{"kind": "preprint", "id": "PPR1", "title": "Partial reprogramming X",
                               "server": "bioRxiv", "date": "2026-11-12", "doi": "10.1/x",
                               "link": "https://doi.org/10.1/x"}],
            }
        }
        return radar.render(sections, since="2026-11-16", until="2026-11-30", errors=[])

    def test_etiquetas_obligatorias(self):
        md = self._render()
        self.assertIn("no se envía", md)
        self.assertIn("sin revisión por pares", md)
        self.assertIn("NCT07290244", md)

    def test_no_se_cuela_al_numero(self):
        """Aunque el radar se pasara como candidatos, compose no extrae nada."""
        import draft_compose

        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as fh:
            fh.write(self._render())
        self.assertEqual(draft_compose.parse_candidates(Path(fh.name)), [])

    def test_semana_vacia_y_errores_visibles(self):
        md = radar.render({}, since="a", until="b", errors=["ClinicalTrials.gov/x: ReadTimeout"])
        self.assertIn("Semana sin señales", md)
        self.assertIn("ReadTimeout", md)

    def test_monografias_existen(self):
        for key, cfg in radar.RADAR_TOPICS.items():
            self.assertTrue((KB_LONGEVITY / cfg["monografia"]).exists(), key)


class TestAprobacion(unittest.TestCase):
    def test_radar_en_preview(self):
        import approval

        self.assertEqual(approval.radar_markdown(None), "")  # re-preview tras revisión
        self.assertEqual(approval.radar_markdown(Path("/no/existe.md")), approval.RADAR_MISSING)
        with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as fh:
            fh.write("# 📡 Radar\n- 📡 algo\n")
        self.assertIn("📡 algo", approval.radar_markdown(Path(fh.name)))


if __name__ == "__main__":
    unittest.main()
