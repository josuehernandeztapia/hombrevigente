"""Pulso Vigente — radar de avances (preprints + ensayos registrados).

El harvest (harvest.py) solo ve papers ya publicados en revistas (`SRC:MED`):
llega tarde a los avances. El primer ensayo en humanos de reprogramación
parcial (Life Biosciences ER-100, NCT07290244) llevaba meses registrado y el
Pulso nunca lo vio. Este radar abre dos fuentes que watchlist.yml ya declaraba
y nadie consultaba:

  - Preprints (bioRxiv, medRxiv, Research Square… vía Europe PMC `SRC:PPR`)
    → etiqueta "preprint — sin revisión por pares".
  - ClinicalTrials.gov API v2 → solo SEÑALES, no ruido administrativo:
    registro nuevo, resultados publicados, terminado/suspendido, completado.

Contrato editorial (watchlist.yml: "preprint -> etiquetar", "PR = pista, no
cita"): el radar es PARA EL EDITOR. Se adjunta al correo de aprobación y al
issue, NUNCA entra solo al número. draft_compose no lo lee y su formato de
línea (`- 📡 …`) no coincide con el parser de candidatos a propósito.

Uso:  python newsletter/radar.py [--days 14] [--per-source 3]
Salida: newsletter/drafts/radar-YYYY-MM-DD.md (+ GITHUB_OUTPUT radar=…)
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
EPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
CTGOV = "https://clinicaltrials.gov/api/v2/studies"
UA = {"User-Agent": "PulsoVigente-radar/1.0 (contacto@hombrevigente.com)"}

# Contexto de envejecimiento exigido a los preprints de temas cuyo término
# ancla también vive fuera de longevidad ("epigenetic reprogramming" en cáncer
# por VPH, rapamicina en trasplante…). Sin esto, ~la mitad era ruido.
AGING_CTX = (
    'TITLE_ABS:(aging OR ageing OR rejuvenation OR lifespan OR longevity '
    'OR healthspan OR "age-related" OR geroscience)'
)

# Cada tema: anclas (para puntuar si aparecen en el TÍTULO), query de preprints,
# query de ClinicalTrials.gov y `must` — al menos uno debe aparecer en título o
# intervenciones del ensayo (el buscador de CT.gov tokeniza "ER-100"/"Yamanaka"
# y devolvía psoriasis y cardiología).
RADAR_TOPICS: dict[str, dict] = {
    "reprogramacion_parcial": {
        "label": "Reprogramación parcial (Yamanaka / OSK)",
        "monografia": "07_reprogramacion_celular.md",
        # "reprogramming" a secas no: "metabolic/inflammatory reprogramming" es
        # otro concepto (inmunología, cáncer) y llenaba la sección.
        "anchors": ["partial reprogramming", "transient reprogramming", "chemical reprogramming",
                    "yamanaka", "oskm", "osk ", "rejuvenat"],
        "preprints": (
            'TITLE_ABS:("partial reprogramming" OR "epigenetic reprogramming" '
            'OR "chemical reprogramming" OR "Yamanaka factors" OR OSKM)'
        ),
        "aging_ctx": True,
        "ctgov": '"partial reprogramming" OR "epigenetic reprogramming" OR "Yamanaka factors" OR "ER-100"',
        "must": ["partial reprogramming", "transient reprogramming", "chemical reprogramming",
                 "yamanaka", "er-100", "oskm", "rejuvenat"],
    },
    "senoliticos": {
        "label": "Senolíticos",
        "monografia": "05_senescencia_senoliticos.md",
        "anchors": ["senolytic", "senomorphic", "fisetin", "dasatinib", "senescen"],
        "preprints": 'TITLE_ABS:(senolytic OR senolytics OR senomorphic OR dasatinib OR fisetin)',
        "aging_ctx": True,
        "ctgov": 'senolytic OR "dasatinib and quercetin" OR fisetin OR UBX1325 OR navitoclax',
        "must": ["senolytic", "senescen", "fisetin", "dasatinib", "ubx1325"],
    },
    "geroprotectores": {
        "label": "Geroprotectores (rapamicina, metformina…)",
        "monografia": "01_hallmarks_envejecimiento.md",
        "anchors": ["rapamycin", "rapalog", "everolimus", "metformin", "acarbose", "geroprotect"],
        "preprints": 'TITLE_ABS:(rapamycin OR rapalog OR everolimus OR metformin OR acarbose OR geroprotector)',
        "aging_ctx": True,
        "ctgov": '(rapamycin OR sirolimus OR everolimus OR metformin OR acarbose) AND (aging OR longevity OR frailty OR geroprotection)',
        "must": ["aging", "ageing", "longevity", "frailty", "geroprotect"],
    },
    "lpa_edicion_genica": {
        "label": "Lp(a) y edición génica cardiovascular",
        "monografia": "25_biomarcadores_panel_optimizacion.md",
        "anchors": ["lipoprotein(a)", "lp(a)", "base editing", "verve", "lepodisiran",
                    "olpasiran", "zerlasiran", "pelacarsen", "muvalaplin"],
        # Sin el sub-OR anidado de "base editing": Europe PMC hacía timeout (>30 s).
        "preprints": (
            'TITLE_ABS:("lipoprotein(a)" OR lepodisiran OR olpasiran OR zerlasiran OR pelacarsen '
            'OR muvalaplin OR VERVE-102)'
        ),
        "aging_ctx": False,
        "ctgov": ('VERVE-102 OR VERVE-201 OR lepodisiran OR olpasiran OR zerlasiran OR pelacarsen '
                  'OR muvalaplin OR ("base editing" AND (PCSK9 OR ANGPTL3))'),
        "must": ["verve", "lepodisiran", "olpasiran", "zerlasiran", "pelacarsen", "muvalaplin",
                 "lp(a)", "lipoprotein(a)", "pcsk9", "angptl3"],
    },
    "incretinas_nueva_generacion": {
        "label": "Incretinas de nueva generación (orales / triples)",
        "monografia": "17_glp1_metabolismo_longevidad.md",
        "anchors": ["orforglipron", "retatrutide", "amycretin", "cagrisema", "cagrilintide",
                    "survodutide", "oral glp-1", "maridebart"],
        "preprints": ('TITLE_ABS:(orforglipron OR retatrutide OR amycretin OR CagriSema OR cagrilintide '
                      'OR survodutide OR maridebart)'),
        "aging_ctx": False,
        "ctgov": 'orforglipron OR retatrutide OR amycretin OR CagriSema OR survodutide OR maridebart',
        "must": ["orforglipron", "retatrutide", "amycretin", "cagrisema", "cagrilintide",
                 "survodutide", "maridebart", "ly3437943", "ly3502970"],
    },
}

CURATED_SERVERS = ("biorxiv", "medrxiv")
# Días de holgura entre el paro real de un ensayo y la edición del registro
# que lo hace visible (los 3 de pelacarsen: 3–6 semanas, oct→nov 2026).
STOP_LAG_DAYS = 60
MAX_CTGOV_PAGES = 5  # 250 estudios por tema: de sobra para 14 días
SIGNAL_RANK = {"resultados": 4, "detenido": 3, "nuevo": 2, "completado": 1}


# ───────────────────────── utilidades puras (testeables sin red) ─────────────

def _date(s: str | None) -> dt.date | None:
    """CT.gov entrega 'YYYY-MM-DD' o 'YYYY-MM'; Europe PMC 'YYYY-MM-DD'."""
    if not s:
        return None
    try:
        return dt.date.fromisoformat(s if len(s) == 10 else f"{s[:7]}-01")
    except ValueError:
        return None


def _actual_stop_date(sm: dict) -> dt.date | None:
    """Fecha real de paro de un ensayo terminado: término (o término primario)
    de tipo ACTUAL. Una fecha ANTICIPATED no prueba nada."""
    for key in ("primaryCompletionDateStruct", "completionDateStruct"):
        st = sm.get(key) or {}
        if st.get("type") == "ACTUAL":
            d = _date(st.get("date"))
            if d:
                return d
    return None


def trial_signal(study: dict, since: dt.date) -> str | None:
    """Clasifica un estudio CT.gov en una señal editorial o None (ruido).

    Una actualización administrativa (cambio de contacto, fecha verificada) no
    es noticia: solo cuentan registro nuevo, resultados, detención o cierre
    reciente."""
    ps = study.get("protocolSection", {})
    sm = ps.get("statusModule", {})
    status = sm.get("overallStatus", "")
    first = _date(sm.get("studyFirstPostDateStruct", {}).get("date"))
    results = _date(sm.get("resultsFirstPostDateStruct", {}).get("date"))
    updated = _date(sm.get("lastUpdatePostDateStruct", {}).get("date"))
    completed = _date(sm.get("completionDateStruct", {}).get("date"))

    if results and results >= since:
        return "resultados"
    # `lastUpdatePost` fecha la EDICIÓN del registro, no el cambio de estado:
    # un ensayo terminado hace años con un cambio de contacto parecía "detenido
    # esta semana". Para TERMINATED la fecha real de paro es la de término
    # ACTUAL (pelacarsen: paró 15–25 oct, el registro se editó en nov → de ahí
    # la holgura). SUSPENDED/WITHDRAWN no traen fecha de cambio en la API: se
    # omiten antes que inventar una señal.
    if status == "TERMINATED":
        stop = _actual_stop_date(sm)
        if stop and stop >= since - dt.timedelta(days=STOP_LAG_DAYS):
            return "detenido"
        return None
    if first and first >= since:
        return "nuevo"
    if status == "COMPLETED" and completed and completed >= since - dt.timedelta(days=180) \
            and updated and updated >= since:
        return "completado"
    return None


def trial_matches(study: dict, must: list[str]) -> bool:
    ps = study.get("protocolSection", {})
    idm = ps.get("identificationModule", {})
    interventions = ps.get("armsInterventionsModule", {}).get("interventions", []) or []
    text = " ".join(
        [idm.get("briefTitle", ""), idm.get("officialTitle", "")]
        + [i.get("name", "") for i in interventions]
        + [", ".join(i.get("otherNames", []) or []) for i in interventions]
    ).lower()
    return any(m in text for m in must)


def trial_item(study: dict, signal: str) -> dict:
    ps = study.get("protocolSection", {})
    idm = ps.get("identificationModule", {})
    sm = ps.get("statusModule", {})
    phases = ps.get("designModule", {}).get("phases") or []
    nct = idm.get("nctId", "")
    return {
        "kind": "ensayo",
        "id": nct,
        "title": idm.get("briefTitle", "").strip(),
        "signal": signal,
        "status": sm.get("overallStatus", ""),
        "phase": "/".join(p.replace("PHASE", "Fase ").replace("EARLY_Fase 1", "Fase 0") for p in phases
                          if p != "NA") or "s/fase",
        "sponsor": ps.get("sponsorCollaboratorsModule", {}).get("leadSponsor", {}).get("name", ""),
        "why_stopped": (sm.get("whyStopped") or "").strip(),
        "link": f"https://clinicaltrials.gov/study/{nct}",
    }


def preprint_score(item: dict, anchors: list[str]) -> int:
    title = (item.get("title") or "").lower()
    server = (item.get("server") or "").lower()
    s = 0
    if any(a in title for a in anchors):
        s += 3  # el tema es EL tema del paper, no una mención en el abstract
    if any(c in server for c in CURATED_SERVERS):
        s += 1
    if "review" in title:
        s -= 1  # una revisión narrativa no es un avance
    return s


def preprint_item(raw: dict) -> dict:
    server = (raw.get("bookOrReportDetails") or {}).get("publisher") or raw.get("source", "")
    doi = raw.get("doi", "")
    pid = raw.get("id", "")
    return {
        "kind": "preprint",
        "id": pid,
        "title": (raw.get("title") or "").rstrip(".").replace("<i>", "").replace("</i>", ""),
        "server": server,
        "date": raw.get("firstPublicationDate", ""),
        "doi": doi,
        "link": f"https://doi.org/{doi}" if doi else f"https://europepmc.org/abstract/PPR/{pid}",
    }


SIGNAL_LABEL = {
    "resultados": "📊 resultados publicados",
    "detenido": "⛔ detenido",
    "nuevo": "🆕 registro nuevo",
    "completado": "✅ completado",
}


def render(sections: dict[str, dict], *, since: str, until: str, errors: list[str]) -> str:
    """Markdown del radar. Las líneas usan `- 📡` — draft_compose solo acepta
    `- ⭐`/`- •`, así que aunque alguien pasara este archivo como candidatos,
    nada de aquí podría colarse al número."""
    lines = [
        f"# 📡 Radar de avances — {until}",
        "",
        f"Ventana {since} → {until}. **Para el editor, no se envía.** "
        "Preprint = sin revisión por pares · Ensayo = registrado, sin resultados salvo que diga 📊. "
        "Nada de esto entra al Pulso sin que tú lo pidas y se verifique la fuente primaria.",
        "",
    ]
    total = 0
    for key, sec in sections.items():
        pre, tri = sec["preprints"], sec["ensayos"]
        if not pre and not tri:
            continue
        lines.append(f"## {sec['label']}  ·  `{sec['monografia']}`")
        for it in tri:
            lines.append(
                f"- 📡 **[ensayo · {SIGNAL_LABEL[it['signal']]}]** {it['title']} — "
                f"{it['sponsor']} · {it['phase']} · {it['status']}  \n"
                + (f"  Motivo (registro): {it['why_stopped'][:200]}  \n" if it.get("why_stopped") else "")
                + f"  {it['id']} · {it['link']}"
            )
            total += 1
        for it in pre:
            lines.append(
                f"- 📡 **[preprint · sin revisión por pares]** {it['title']} — "
                f"*{it['server']}* ({it['date']})  \n"
                f"  {('DOI ' + it['doi']) if it['doi'] else it['id']} · {it['link']}"
            )
            total += 1
        lines.append("")
    if total == 0:
        lines.append("_Semana sin señales en el radar._")
    if errors:
        lines += ["", "> ⚠️ Fuentes que no respondieron: " + "; ".join(errors)]
    return "\n".join(lines).rstrip() + "\n"


# ───────────────────────── red ───────────────────────────────────────────────

def _get(url: str, params: dict | None = None, tries: int = 2):
    """GET con un reintento: Europe PMC hace timeouts esporádicos (>30 s)."""
    import requests

    for attempt in range(tries):
        try:
            r = requests.get(url, params=params, headers=UA, timeout=45)
            r.raise_for_status()
            return r
        except requests.RequestException:
            if attempt == tries - 1:
                raise
            time.sleep(3)


def fetch_preprints(cfg: dict, since: str, until: str, n: int) -> list[dict]:
    import requests
    from urllib.parse import quote

    q = f"{cfg['preprints']}"
    if cfg.get("aging_ctx"):
        q += f" AND {AGING_CTX}"
    q += f" AND (FIRST_PDATE:[{since} TO {until}]) AND SRC:PPR"
    # 100 por página: el filtro de "tema en el título" corre después, igual
    # que en CT.gov — con 25 se podía quedar fuera un preprint relevante.
    r = _get(f"{EPMC}?query={quote(q)}&format=json&pageSize=100&resultType=core")
    items = [preprint_item(x) for x in r.json().get("resultList", {}).get("result", [])]
    items = [i for i in items if preprint_score(i, cfg["anchors"]) >= 3]
    items.sort(key=lambda i: (preprint_score(i, cfg["anchors"]), i["date"]), reverse=True)
    return items[:n]


def _ctgov_studies(params: dict, max_pages: int = MAX_CTGOV_PAGES) -> list[dict]:
    """Todas las páginas (hasta max_pages): el filtro de relevancia y señal
    corre DESPUÉS, así que quedarse en la página 1 podía perder un registro
    nuevo o unos resultados que vinieran en la 2."""
    studies: list[dict] = []
    token = None
    for _ in range(max_pages):
        page = dict(params, pageToken=token) if token else params
        data = _get(CTGOV, params=page).json()
        studies += data.get("studies", [])
        token = data.get("nextPageToken")
        if not token:
            break
        time.sleep(0.3)
    if token:
        print(f"::warning::radar: CT.gov truncado a {max_pages} páginas ({params['query.term'][:40]}…)",
              file=sys.stderr)
    return studies


def fetch_trials(cfg: dict, since: dt.date, n: int) -> list[dict]:
    params = {
        "query.term": cfg["ctgov"],
        "filter.advanced": f"AREA[LastUpdatePostDate]RANGE[{since.isoformat()},MAX]",
        "pageSize": 50,
        "fields": ",".join([
            "protocolSection.identificationModule",
            "protocolSection.statusModule",
            "protocolSection.sponsorCollaboratorsModule",
            "protocolSection.designModule",
            "protocolSection.armsInterventionsModule",
        ]),
    }
    out = []
    for st in _ctgov_studies(params):
        if not trial_matches(st, cfg["must"]):
            continue
        sig = trial_signal(st, since)
        if sig:
            out.append(trial_item(st, sig))
    out.sort(key=lambda i: SIGNAL_RANK[i["signal"]], reverse=True)
    return out[:n]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=14)
    ap.add_argument("--per-source", type=int, default=3)
    args = ap.parse_args()

    today = dt.date.today()
    since_d = today - dt.timedelta(days=args.days)
    since, until = since_d.isoformat(), today.isoformat()

    sections: dict[str, dict] = {}
    errors: list[str] = []
    for key, cfg in RADAR_TOPICS.items():
        sec = {"label": cfg["label"], "monografia": cfg["monografia"], "preprints": [], "ensayos": []}
        try:
            sec["preprints"] = fetch_preprints(cfg, since, until, args.per_source)
        except Exception as e:  # noqa: BLE001 — una fuente caída no tumba el radar
            errors.append(f"preprints/{key}: {type(e).__name__}")
        try:
            sec["ensayos"] = fetch_trials(cfg, since_d, args.per_source)
        except Exception as e:  # noqa: BLE001
            errors.append(f"ClinicalTrials.gov/{key}: {type(e).__name__}")
        sections[key] = sec
        time.sleep(0.6)  # cortesía con Europe PMC / CT.gov

    for err in errors:
        print(f"::warning::radar: {err}", file=sys.stderr)

    out_dir = HERE / "drafts"
    out_dir.mkdir(exist_ok=True)
    out = out_dir / f"radar-{until}.md"
    out.write_text(render(sections, since=since, until=until, errors=errors), encoding="utf-8")
    n = sum(len(s["preprints"]) + len(s["ensayos"]) for s in sections.values())
    print(f"Escrito {out} · {n} señales · {len(errors)} fuentes con error")
    gh = os.environ.get("GITHUB_OUTPUT")
    if gh:
        with Path(gh).open("a") as fh:
            fh.write(f"radar={out.relative_to(HERE.parent)}\n")


if __name__ == "__main__":
    main()
