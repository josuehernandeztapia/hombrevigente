#!/usr/bin/env python3
"""
El correo del Pulso no debe mostrar la tabla interna "Editorial bridge".

Del Nº001 al Nº020 todos los números llegaron a suscriptores con la tabla de
topic_ssot/monografía/bridge (a veces dos, una diciendo "verificar antes de
merge"). bridge_export la sigue leyendo del .md; solo el HTML la omite.

Corre contra TODOS los números reales del repo: cada variante de título que
haya inventado el LLM queda cubierta.

Run: python -m pytest rag-bot/test_newsletter_render.py -q
"""
import re
import sys
import types
import unittest
from pathlib import Path

NEWSLETTER = Path(__file__).resolve().parent.parent / "newsletter"
sys.path.insert(0, str(NEWSLETTER))

# CI de rag-bot no instala markdown/pyyaml/jinja2; la función probada es pura.
for _mod in ("markdown", "yaml", "jinja2"):
    try:  # pragma: no cover
        __import__(_mod)
    except ImportError:  # pragma: no cover
        stub = types.ModuleType(_mod)
        if _mod == "jinja2":
            stub.Template = object
        sys.modules[_mod] = stub

import render  # noqa: E402

ISSUES = sorted((NEWSLETTER / "issues").glob("*.md"))


def _body(path: Path) -> str:
    raw = path.read_text(encoding="utf-8")
    return re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.DOTALL).group(2).strip()


class TestSinTablaInterna(unittest.TestCase):
    def test_hay_numeros(self):
        self.assertGreaterEqual(len(ISSUES), 20)

    def test_ningun_numero_muestra_bridge(self):
        for p in ISSUES:
            out = render.strip_internal_sections(_body(p))
            self.assertNotIn("bridge", out.lower(), p.name)
            self.assertNotIn("topic_ssot", out.lower(), p.name)

    def test_contenido_editorial_intacto(self):
        """Solo caen encabezados de bridge; bloques, Bottom line y disclaimer quedan."""
        for p in ISSUES:
            body = _body(p)
            out = render.strip_internal_sections(body)
            for h in re.findall(r"^#{1,6} .*", body, re.MULTILINE):
                if "bridge" not in h.lower():
                    self.assertIn(h, out, f"{p.name}: se perdió {h!r}")
            # el disclaimer siempre sobrevive
            self.assertTrue(
                re.search(r"(médic|disclaimer)", out[-1500:], re.IGNORECASE),
                f"{p.name}: sin disclaimer al final",
            )

    def test_separadores_limpios(self):
        out = render.strip_internal_sections(
            "Texto\n\n---\n\n### Editorial bridge\n\n| a | b |\n|---|---|\n\n---\n\n*Disclaimer*\n\n"
            "---\n\n## Editorial bridge (auto)\n\n| x |\n\n- **A** = patch"
        )
        self.assertEqual(out, "Texto\n\n---\n\n\n*Disclaimer*")
        self.assertNotRegex(out, r"---\s*$")


if __name__ == "__main__":
    unittest.main()
