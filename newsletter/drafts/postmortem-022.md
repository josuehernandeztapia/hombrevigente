# Post-mortem Pulso — 2026-12-022

- **Modo:** `shadow` (sin publicación real)
- **Generado:** 2026-12-24T19:53:03Z
- **Issue:** `newsletter/issues/2026-12-022.md`

## Checklist automático

### ✅ Pass
- Frontmatter YAML parseable
- Subject: El ensayo 2×2×2 que vincula tu omega-3 con tu edad biológica
- TLDR presente
- Fuente OK: Accionable — La medicina de precisión entra a las 
- Fuente OK: Frontera — Lo que la senescencia celular podría re
- Fuente OK: AI × Longevity — Una revisión crítica pone el hype
- Fuente OK: Contexto / Voz — DO-HEALTH conecta tu "capacidad i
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
    "fecha": "2026-12-24",
    "bloque": "Accionable",
    "bridge_type": "A",
    "topic_ssot": "lipidos_apob",
    "monografia": "25_biomarcadores_panel_optimizacion.md",
    "pmid_doi": "s12872-026-07170-0",
    "evidence_level": "E3",
    "title": "La medicina de precisión entra a las terapias para bajar tu LDL-C",
    "fuente": "BMC Cardiovasc Disord 2026, PMID 43206718.",
    "summary": "El mensaje de fondo no cambia: el **LDL-C y el ApoB** siguen siendo de los marcadores con mayor respaldo para riesgo cardiovascular, y la dirección del campo es hacia una optimización más individualizada —no hacia protocolos genéricos. **Lo que SÍ puedes mover hoy:** conoce tu ApoB y LDL-C actuales, discute con tu médico qué tan agresivo debe ser tu objetivo según tu perfil de riesgo completo (no solo un número), y recuerda que la \"precisión\" en este campo todavía está en consolidación de evidencia, no en un protocolo listo para autoaplicar.",
    "exported_at": "2026-12-24T19:53:03.504838+00:00",
    "status": "pending"
  },
  {
    "id": "bridge-2026-12-022-ai-longevity",
    "issue_path": "newsletter/issues/2026-12-022.md",
    "numero": "022",
    "fecha": "2026-12-24",
    "bloque": "AI × Longevity",
    "bridge_type": "A",
    "topic_ssot": "diseno_proteinas",
    "monografia": "01_hallmarks_envejecimiento.md",
    "pmid_doi": "dddt.s655569",
    "evidence_level": "E3",
    "title": "Una revisión crítica pone el hype de la IA en descubrimiento de fármacos en perspectiva",
    "fuente": "Drug Des Devel Ther 2026, PMID 43190142.",
    "summary": "Es sano leer estas revisiones junto a los titulares de \"la IA descubrió un fármaco en semanas\". La realidad documentada es más matizada: la IA acelera etapas específicas del proceso (cribado virtual, predicción de estructuras), pero el camino de un candidato hasta un fármaco aprobado sigue siendo largo y regulado. Útil para calibrar expectativas cuando leas anuncios de empresas de IA×bio.",
    "exported_at": "2026-12-24T19:53:03.504998+00:00",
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
