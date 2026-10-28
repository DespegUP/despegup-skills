# DespegUP Skills

Marketplace privado de plugins de Claude Code de DespegUP.

Catálogo con la documentación de cada plugin (para qué sirve, cómo se instala y cómo se usa): abre [`vault.html`](vault.html) en el navegador.

| Plugin | Skill | Para qué |
|---|---|---|
| `dup-anuncios` | `/dup-anuncios:angulos` | Criterio de ángulos de la metodología Alquimia: auditar anuncios, generar ángulos express y flujos profundos (Deep Layer, Reframe Engine, Angle Forge captación y retargeting) |

> ⚠️ Mantén este repositorio **privado**. Contiene metodología de un programa de formación (Alquimia).

## 1. Subirlo a GitHub (una sola vez)

```bash
cd despegup-skills
git init
git add .
git commit -m "Plugin alquimia v1.0.0"
gh repo create TU-USUARIO/despegup-skills --private --source=. --push
```

Sin `gh`: crea el repo privado en github.com, después `git remote add origin ...` y `git push -u origin main`.

## 2. Instalarlo en cualquier proyecto

Dentro de Claude Code:

```
/plugin marketplace add TU-USUARIO/despegup-skills
/plugin install dup-anuncios@despegup
```

O desde la terminal:

```bash
claude plugin marketplace add TU-USUARIO/despegup-skills
claude plugin install dup-anuncios@despegup --scope project
```

- `--scope user`: disponible en todos tus proyectos.
- `--scope project`: solo en el proyecto actual (queda registrado en `.claude/settings.json`).

Al ser un repo privado, Claude Code usa tus credenciales de git (`gh auth login` o SSH).

## 3. Usarlo

La skill se activa sola cuando trabajas con anuncios, hooks, guiones o ángulos. También puedes llamarla directamente:

```
/dup-anuncios:angulos audita este anuncio: [pega el guion]
/dup-anuncios:angulos dame 5 ángulos express para [oferta] dirigidos a [avatar]
/dup-anuncios:angulos modo profundo: mapa de creencias del avatar de docs/avatar.md
```

Funciona mejor si el proyecto tiene la investigación del avatar, la oferta y el contexto de la marca en archivos (por ejemplo, en `docs/`) o en el `CLAUDE.md`.

## 4. Compartirlo con el equipo en un proyecto

Añade esto al `.claude/settings.json` del proyecto y súbelo al repo:

```json
{
  "extraKnownMarketplaces": {
    "despegup": {
      "source": { "source": "github", "repo": "TU-USUARIO/despegup-skills" }
    }
  },
  "enabledPlugins": {
    "dup-anuncios@despegup": true
  }
}
```

Cada persona necesita acceso al repo privado. Al abrir el proyecto y aceptar la confianza de la carpeta, Claude Code ofrece instalar el marketplace y el plugin.

## 5. Actualizar

1. Edita los archivos y **sube el `version`** en `plugins/dup-anuncios/.claude-plugin/plugin.json` (p. ej. 1.0.0 → 1.1.0). Si no lo subes, Claude Code no detecta la actualización.
2. Actualiza la ficha del plugin en `vault.html` (lista `PLUGINS`).
3. Haz `git push`.
4. En cada equipo: `/plugin` → Marketplaces → despegup → Update, o desde la terminal:

```bash
claude plugin marketplace update despegup
claude plugin update dup-anuncios@despegup
```

## 6. Añadir más skills o plugins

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
└── plugins/dup-anuncios/
    ├── .claude-plugin/plugin.json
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
