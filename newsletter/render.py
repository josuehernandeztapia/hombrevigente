"""Renderiza un número (.md con frontmatter) a HTML usando templates/email.html."""
from pathlib import Path
import re
import markdown
import yaml
from jinja2 import Template

HERE = Path(__file__).parent
TEMPLATE = HERE / "templates" / "email.html"


# El LLM titula la tabla a su modo ("Editorial bridge (SSOT)", "Tabla Editorial
# — Bridge a monografías HV"…); "bridge" en un encabezado basta.
_INTERNAL_HEADING = re.compile(r"^#{1,6}\s.*\bbridge\b", re.IGNORECASE)
_HEADING = re.compile(r"^#{1,6}\s")
_RULE = re.compile(r"^\s*(-{3,}|\*{3,}|_{3,})\s*$")


def strip_internal_sections(body_md: str) -> str:
    """Quita del CORREO las secciones internas "Editorial bridge".

    La tabla es para bridge_export (que lee el .md, no este HTML), pero se
    renderizaba tal cual: los Nº017–020 llegaron a suscriptores con una tabla
    de topic_ssot/monografía y hasta "auto — verificar antes de merge". La
    sección termina en la siguiente línea `---` o el siguiente encabezado.
    Luego colapsa separadores `---` que quedaron repetidos o al final."""
    out: list[str] = []
    skipping = False
    for line in body_md.splitlines():
        if _INTERNAL_HEADING.match(line):
            skipping = True
            continue
        if skipping and (_RULE.match(line) or _HEADING.match(line)):
            skipping = False
        if not skipping:
            out.append(line)

    cleaned: list[str] = []
    last_content = ""  # última línea no vacía conservada
    for line in out:
        if _RULE.match(line) and (not last_content or _RULE.match(last_content)):
            continue  # separador duplicado o al inicio
        cleaned.append(line)
        if line.strip():
            last_content = line
    while cleaned and (not cleaned[-1].strip() or _RULE.match(cleaned[-1])):
        cleaned.pop()
    return "\n".join(cleaned)


def parse_issue(md_path: Path) -> dict:
    raw = md_path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.DOTALL)
    if not m:
        raise ValueError(f"{md_path} no tiene frontmatter YAML (---).")
    meta = yaml.safe_load(m.group(1)) or {}
    body_md = strip_internal_sections(m.group(2).strip())
    meta["body_html"] = markdown.markdown(body_md, extensions=["extra", "sane_lists"])
    return meta


def render(md_path: Path) -> dict:
    meta = parse_issue(md_path)
    tpl = Template(TEMPLATE.read_text(encoding="utf-8"))
    html = tpl.render(
        subject=meta.get("subject", "Pulso Vigente"),
        preheader=meta.get("preheader", ""),
        numero=meta.get("numero", ""),
        body_html=meta["body_html"],
    )
    return {
        "subject": meta.get("subject", "Pulso Vigente"),
        "audiencia": meta.get("audiencia", "plus"),
        "html": html,
    }


if __name__ == "__main__":
    import sys
    out = render(Path(sys.argv[1]))
    preview = HERE / "preview.html"
    preview.write_text(out["html"], encoding="utf-8")
    print(f"Preview escrito en {preview} ·", out["subject"])
