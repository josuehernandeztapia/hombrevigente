# Post-mortem Pulso — 2026-12-021

- **Modo:** `shadow` (sin publicación real)
- **Generado:** 2026-12-13T06:04:46Z
- **Issue:** `newsletter/issues/2026-12-021.md`

## Checklist automático

### ✅ Pass
- Frontmatter YAML parseable
- Subject: Pulso Vigente Nº021 — La inyección que se aplica *durante* e
- TLDR presente
- Fuente OK: Accionable — Bajar el LDL *antes* de la angioplast
- Fuente OK: Frontera — Terapia génica contra células senescent
- Fuente OK: AI × Longevity — El nuevo estándar para medir tu e
- Fuente OK: Contexto / Voz — Lo que los monos ardilla revelan 
- Tabla bridge: 0×A, 0×C, 0 vacías
- Render OK → `newsletter/runs/2026-12-021-preview.html`
- Social pack: 4 archivos en `social/021/`
- RAG patch dry-run: nada pendiente o ya aplicado
- Send: omitido (PULSO_MODE=shadow)

### ⚠️ Revisar (post-mortem humano)
- Ningún bridge tipo A — RAG no se enriquecerá
- Bridge export: 0 entradas tipo A

## Salida bridge export (dry-run)
```
2026-12-021.md: 0 bridge(s) tipo A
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
