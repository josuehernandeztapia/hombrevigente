# Post-mortem Pulso — 2026-12-021

- **Modo:** `shadow` (sin publicación real)
- **Generado:** 2026-12-04T08:34:50Z
- **Issue:** `newsletter/issues/2026-12-021.md`

## Checklist automático

### ✅ Pass
- Frontmatter YAML parseable
- Subject: Pulso Vigente Nº021 — El orden importa: bajar el LDL antes d
- TLDR presente
- Fuente OK: Accionable — ¿Importa el momento en que bajas tu L
- Fuente OK: Frontera — La senescencia celular, ahora en la mir
- Fuente OK: AI × Longevity — La IA quiere resolver el problema
- Fuente OK: Contexto / Voz — El eje metabolismo-proteostasis, 
- Tabla bridge: 3×A, 1×C, 0 vacías
- Render OK → `newsletter/runs/2026-12-021-preview.html`
- Social pack: 4 archivos en `social/021/`
- Bridge export dry-run OK (ver salida abajo)
- RAG patch dry-run: nada pendiente o ya aplicado
- Send: omitido (PULSO_MODE=shadow)

### ⚠️ Revisar (post-mortem humano)
- _(ninguno)_

## Salida bridge export (dry-run)
```
2026-12-021.md: 3 bridge(s) tipo A
[
  {
    "id": "bridge-2026-12-021-accionable",
    "issue_path": "newsletter/issues/2026-12-021.md",
    "numero": "021",
    "fecha": "2026-12-04",
    "bloque": "Accionable",
    "bridge_type": "A",
    "topic_ssot": "lipidos_apob",
    "monografia": "25_biomarcadores_panel_optimizacion.md",
    "pmid_doi": "jama.2026.17302",
    "evidence_level": "E3",
    "title": "¿Importa el momento en que bajas tu LDL, no solo cuánto lo bajas?",
    "fuente": "JAMA 2026, PMID 42666092, DOI 10.1001/jama.2026.17302.",
    "summary": "Este es un ensayo en población con enfermedad cardiovascular establecida y en contexto de urgencia — no es una recomendación para automedicarte ni para \"adelantarte\" a tu cardiólogo. Lo que sí es accionable hoy: si tu ApoB o LDL llevan años \"en el radar\" sin que nadie actúe, este estudio es otro recordatorio de que **la ventana para intervenir importa**. No esperes al evento agudo para que el tema se vuelva prioridad clínica. Mide tu ApoB, documenta la tendencia, y si tu médico plantea terapia de reducción de lípidos, la conversación sobre *cuándo* iniciarla es tan válida como la de *con qué*.",
    "exported_at": "2026-12-04T08:34:50.556617+00:00",
    "status": "pending"
  },
  {
    "id": "bridge-2026-12-021-frontera",
    "issue_path": "newsletter/issues/2026-12-021.md",
    "numero": "021",
    "fecha": "2026-12-04",
    "bloque": "Frontera",
    "bridge_type": "A",
    "topic_ssot": "senescencia_senoliticos",
    "monografia": "05_senescencia_senoliticos.md",
    "pmid_doi": "acel.70871",
    "evidence_level": "E2",
    "title": "La senescencia celular, ahora en la mira de la artrosis",
    "fuente": "Aging Cell 2026, PMID 43101910, DOI 10.1111/acel.70871.",
    "summary": "Todavía estamos en fase preclínica — modelos, no pacientes. Pero el patrón es consistente con lo que ya veníamos reportando: la senescencia celular se está consolidando como diana terapéutica transversal (piel, metabolismo, articulaciones). Nada que implementar hoy; sí algo que vigilar si te interesa el eje inflamación-envejecimiento.",
    "exported_at": "2026-12-04T08:34:50.556765+00:00",
    "status": "pending"
  },
  {
    "id": "bridge-2026-12-021-ai-longevity",
    "issue_path": "newsletter/issues/2026-12-021.md",
    "numero": "021",
    "fecha": "2026-12-04",
    "bloque": "AI × Longevity",
    "bridge_type": "A",
    "topic_ssot": "descubrimiento_farmacos_ia",
    "monografia": "01_hallmarks_envejecimiento.md",
    "pmid_doi": "acel.70847",
    "evidence_level": "E3",
    "title": "La IA quiere resolver el problema de medir tu edad biológica",
    "fuente": "Aging Cell 2026, PMID 43078670, DOI 10.1111/acel.70847.",
    "summary": "El campo de los \"relojes de envejecimiento\" sigue madurando, y la convergencia hacia marcos multimodales es una señal de que la ciencia reconoce las limitaciones de un solo biomarcador. Si usas algún test comercial de edad biológica, trátalo como una fotografía de baja resolución — útil para tendencia, no para decisiones clínicas definitivas.",
    "exported_at": "2026-12-04T08:34:50.556894+00:00",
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
