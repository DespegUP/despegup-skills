# Mantenimiento de DespegUP Skills

Para quien edita los plugins. Si solo quieres usarlos, ve al [README](README.md).

> ⚠️ Mantén este repositorio **privado**. Contiene metodología y bibliotecas de programas de formación de pago.

[`vault.html`](vault.html) es el catálogo detallado de los plugins: descárgalo y ábrelo en el navegador (GitHub solo muestra su código).

## Compartirlo con el equipo en un proyecto

Añade esto al `.claude/settings.json` del proyecto y súbelo al repo:

```json
{
  "extraKnownMarketplaces": {
    "despegup": {
      "source": { "source": "github", "repo": "DespegUP/despegup-skills" }
    }
  },
  "enabledPlugins": {
    "dup-anuncios@despegup": true
  }
}
```

Cada persona necesita acceso al repo privado. Al abrir el proyecto y aceptar la confianza de la carpeta, Claude Code ofrece instalar el marketplace y el plugin.

## Publicar una actualización

1. Edita los archivos y **sube el `version`** en `plugins/<plugin>/.claude-plugin/plugin.json` (p. ej. 1.0.0 → 1.1.0). Si no lo subes, Claude Code no detecta la actualización.
2. Actualiza la ficha del plugin en `vault.html` (lista `PLUGINS`) y, si cambia lo que ve el usuario, el `README.md`.
3. Haz `git push`.
4. En cada equipo: `/plugin` → Marketplaces → despegup → Update, o desde la terminal:

```bash
claude plugin marketplace update despegup
claude plugin update dup-anuncios@despegup
```

## Añadir más skills o plugins

- **Otra skill dentro de dup-anuncios:** crea `plugins/dup-anuncios/skills/<nombre>/SKILL.md` y se invocará como `/dup-anuncios:<nombre>`.
- **Un plugin nuevo:** crea `plugins/<plugin>/` con su `.claude-plugin/plugin.json` y añádelo a la lista `plugins` de `.claude-plugin/marketplace.json`.

Antes de subir, valida:

```bash
claude plugin validate .
```

## Estructura

```
despegup-skills/
├── .claude-plugin/marketplace.json
├── plugins/dup-video/
│   ├── .claude-plugin/plugin.json
│   ├── skills/analisis-edicion/
│   │   ├── SKILL.md
│   │   ├── scripts/analizar_edicion.py   (ffmpeg + gemini-api)
│   │   └── prompts/                      (sistema.md, analisis.md: editables)
│   └── skills/doctor/
│       ├── SKILL.md
│       └── scripts/doctor.py             (diagnóstico de requisitos)
├── plugins/dup-reels/
│   ├── .claude-plugin/plugin.json
│   └── skills/dup-fabrica-reels/
│       ├── SKILL.md
│       ├── references/                   (estructuras, guion, ángulos, ganchos, formatos…)
│       ├── scripts/comprobar_tanda.py    (valida la tanda)
│       └── assets/tanda-ejemplo.json
└── plugins/dup-anuncios/
    ├── .claude-plugin/plugin.json
    ├── skills/dup-fabrica-anuncios/
    │   ├── SKILL.md
    │   ├── references/                   (método, 78 ángulos, ganchos, formatos, datos)
    │   ├── scripts/matriz.py             (valida y multiplica piezas)
    │   └── assets/tanda-ejemplo.json
    └── skills/angulos/
        ├── SKILL.md
        └── references/
            ├── capas-de-angulo.md        (Deep Layer)
            ├── creencias-y-reframes.md   (Reframe Engine)
            ├── captacion.md              (Angle Forge Captación)
            ├── retargeting.md            (Angle Forge Retargeting)
            ├── estilo-y-ejecucion.md     (ponencias de Hugo, sep 2026)
            └── mapa-investigacion.md     (bloques de Avatar Research y Story Architect)
```
