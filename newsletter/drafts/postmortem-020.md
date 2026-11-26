# Post-mortem Pulso — 2026-11-020

- **Modo:** `shadow` (sin publicación real)
- **Generado:** 2026-11-26T22:54:22Z
- **Issue:** `newsletter/issues/2026-11-020.md`

## Checklist automático

### ✅ Pass
- Frontmatter YAML parseable
- Subject: Pulso Vigente Nº020 — Apagar 3 genes convierte ratones jóven
- TLDR presente
- Fuente OK: Accionable — Lo que la pediatría del colesterol te
- Fuente OK: Frontera — Apagar 3 genes de autofagia envejece ra
- Fuente OK: AI × Longevity — Un mapa de IA para encontrar gero
- Fuente OK: Contexto / Voz — Lo que los ratones nos enseñan so
- Tabla bridge: 3×A, 1×C, 0 vacías
- Render OK → `newsletter/runs/2026-11-020-preview.html`
- Social pack: 4 archivos en `social/020/`
- Bridge export dry-run OK (ver salida abajo)
- RAG patch dry-run: nada pendiente o ya aplicado
- Send: omitido (PULSO_MODE=shadow)

### ⚠️ Revisar (post-mortem humano)
- _(ninguno)_

## Salida bridge export (dry-run)
```
2026-11-020.md: 3 bridge(s) tipo A
[
  {
    "id": "bridge-2026-11-020-accionable",
    "issue_path": "newsletter/issues/2026-11-020.md",
    "numero": "020",
    "fecha": "2026-11-26",
    "bloque": "Accionable",
    "bridge_type": "A",
    "topic_ssot": "lipidos_apob",
    "monografia": "25_biomarcadores_panel_optimizacion.md",
    "pmid_doi": "14656566.2026.2763328",
    "evidence_level": "E3",
    "title": "Lo que la pediatría del colesterol te recuerda sobre tu propio ApoB",
    "fuente": "Expert Opin Pharmacother 2026, PMID 43021678.",
    "summary": "El mensaje de fondo no es solo pediátrico. La lógica detrás del manejo temprano de HF —reducir la \"carga-años\" de LDL/ApoB antes de que haga daño acumulado— aplica también a ti como adulto. **Lo que SÍ puedes mover hoy:** pide un panel que incluya **ApoB** (no solo LDL-C), conoce tu número de referencia, y trabájalo con alimentación, actividad física y, si tu médico lo indica, terapia farmacológica. Cuanto antes se optimiza, menor la exposición acumulada.",
    "exported_at": "2026-11-26T22:54:22.502553+00:00",
    "status": "pending"
  },
  {
    "id": "bridge-2026-11-020-frontera",
    "issue_path": "newsletter/issues/2026-11-020.md",
    "numero": "020",
    "fecha": "2026-11-26",
    "bloque": "Frontera",
    "bridge_type": "A",
    "topic_ssot": "autofagia_espermidina",
    "monografia": "04_autofagia_spermidina.md",
    "pmid_doi": "s41418-026-01934-z",
    "evidence_level": "E2",
    "title": "Apagar 3 genes de autofagia envejece ratones a velocidad acelerada",
    "fuente": "Cell Death Differ 2026, PMID 43039929.",
    "summary": "Es evidencia preclínica (ratón), no humana — se estudia como mecanismo, no como intervención lista para usarse. Pero conecta directamente con el interés creciente en moduladores de autofagia como la **espermidina**, que se investiga por su capacidad de inducir este mismo proceso de limpieza celular. Aún en investigación en humanos; no es base para afirmar reversión de edad.",
    "exported_at": "2026-11-26T22:54:22.502718+00:00",
    "status": "pending"
  },
  {
    "id": "bridge-2026-11-020-ai-longevity",
    "issue_path": "newsletter/issues/2026-11-020.md",
    "numero": "020",
    "fecha": "2026-11-26",
    "bloque": "AI × Longevity",
    "bridge_type": "A",
    "topic_ssot": "descubrimiento_farmacos_ia",
    "monografia": "01_hallmarks_envejecimiento.md",
    "pmid_doi": "s10522-026-10543-9",
    "evidence_level": "E3",
    "title": "Un mapa de IA para encontrar geroprotectores escondidos en la naturaleza",
    "fuente": "Biogerontology 2026, PMID 43024109.",
    "summary": "Esto es minería computacional de candidatos — un paso de identificación, no de validación clínica. Ningún compuesto señalado aquí debe asumirse como geroprotector confirmado en humanos todavía; es radar de frontera, no protocolo.",
    "exported_at": "2026-11-26T22:54:22.502854+00:00",
    "status": "pending"
  }
]
```

## Próximo finetune

1. Corrige warnings arriba en el issue.
2. Vuelve a correr: `python newsletter/rehearsal.py <issue>`
3. Cuando post-mortem limpio → merge a `main` (envío real) o dispatch con `PULSO_MODE=production`.

## Modos

| Modo | Envío email | Redes auto | Uso |
|------|-------------|------------|-----|
| `shadow` (default rehearsal) | No | No | Validar flujo + post-mortem |
| `production` | Sí (merge main + secrets) | Sí (carril auto) | Operación real |
