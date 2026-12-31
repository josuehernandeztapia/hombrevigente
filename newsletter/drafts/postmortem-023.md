# Post-mortem Pulso — 2026-12-023

- **Modo:** `shadow` (sin publicación real)
- **Generado:** 2026-12-31T20:49:54Z
- **Issue:** `newsletter/issues/2026-12-023.md`

## Checklist automático

### ✅ Pass
- Frontmatter YAML parseable
- Subject: Pulso Vigente Nº023 — La IA diseñó una enzima desde cero (0 
- TLDR presente
- Fuente OK: Accionable — El colesterol lleva décadas contando 
- Fuente OK: Frontera — Autofagia, senescencia y sistema inmune
- Fuente OK: AI × Longevity — Una metaloenzima diseñada sin pla
- Fuente OK: Contexto / Voz — Tu reloj circadiano entra oficial
- Tabla bridge: 0×A, 0×C, 0 vacías
- Render OK → `newsletter/runs/2026-12-023-preview.html`
- Social pack: 4 archivos en `social/023/`
- RAG patch dry-run: nada pendiente o ya aplicado
- Send: omitido (PULSO_MODE=shadow)

### ⚠️ Revisar (post-mortem humano)
- Ningún bridge tipo A — RAG no se enriquecerá
- Bridge export: 0 entradas tipo A

## Salida bridge export (dry-run)
```
2026-12-023.md: 0 bridge(s) tipo A
[]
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
