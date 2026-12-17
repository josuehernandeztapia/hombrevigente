# Post-mortem Pulso — 2026-12-022

- **Modo:** `shadow` (sin publicación real)
- **Generado:** 2026-12-17T18:53:50Z
- **Issue:** `newsletter/issues/2026-12-022.md`

## Checklist automático

### ✅ Pass
- Frontmatter YAML parseable
- Subject: El colesterol editado genéticamente enfrenta su pregunta inc
- TLDR presente
- Fuente OK: Accionable — La edición de PCSK9 ya está en clínic
- Fuente OK: Frontera — El gen de la autofagia no siempre alarg
- Fuente OK: AI × Longevity — La IA en descubrimiento de fármac
- Fuente OK: Contexto / Voz — DO-HEALTH: el omega-3 se asocia c
- Tabla bridge: 2×A, 2×C, 0 vacías
- Render OK → `newsletter/runs/2026-12-022-preview.html`
- Social pack: 4 archivos en `social/022/`
- Bridge export dry-run OK (ver salida abajo)
- RAG patch dry-run: nada pendiente o ya aplicado
- Send: omitido (PULSO_MODE=shadow)

### ⚠️ Revisar (post-mortem humano)
- _(ninguno)_

## Salida bridge export (dry-run)
```
2026-12-022.md: 2 bridge(s) tipo A
[
  {
    "id": "bridge-2026-12-022-accionable",
    "issue_path": "newsletter/issues/2026-12-022.md",
    "numero": "022",
    "fecha": "2026-12-17",
    "bloque": "Accionable",
    "bridge_type": "A",
    "topic_ssot": "lipidos_apob",
    "monografia": "25_biomarcadores_panel_optimizacion.md",
    "pmid_doi": "s41392-026-03111-7",
    "evidence_level": "E3",
    "title": "La edición de PCSK9 ya está en clínica: ahora toca responder si dura",
    "fuente": "Signal Transduct Target Ther 2026, PMID 43193504.",
    "summary": "La edición génica de PCSK9 es, en el mejor escenario, una herramienta futura para perfiles de riesgo muy específicos — y todavía con incógnitas abiertas sobre su durabilidad. **Lo que SÍ puedes mover hoy:** tu **ApoB** sigue siendo el marcador con mayor respaldo para riesgo cardiovascular. Pídelo en tu próximo panel de laboratorio, no solo LDL-C, y trabaja tu número con nutrición, actividad física y lo que tu médico indique.",
    "exported_at": "2026-12-17T18:53:50.355061+00:00",
    "status": "pending"
  },
  {
    "id": "bridge-2026-12-022-ai-longevity",
    "issue_path": "newsletter/issues/2026-12-022.md",
    "numero": "022",
    "fecha": "2026-12-17",
    "bloque": "AI × Longevity",
    "bridge_type": "A",
    "topic_ssot": "diseno_proteinas",
    "monografia": "01_hallmarks_envejecimiento.md",
    "pmid_doi": "dddt.s655569",
    "evidence_level": "E3",
    "title": "La IA en descubrimiento de fármacos pasa de promesa a infraestructura",
    "fuente": "Drug Des Devel Ther 2026, PMID 43190142.",
    "summary": "El valor real de la IA aquí no es \"curar\" nada por sí misma, sino **comprimir años de cribado de laboratorio en semanas de cómputo** — acelerando qué moléculas llegan a ensayos humanos. Para ti como usuario, el impacto es indirecto pero real: más candidatos a péptidos y terapias dirigidas podrían llegar a evaluación clínica más rápido en los próximos años.",
    "exported_at": "2026-12-17T18:53:50.355264+00:00",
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
