---
name: analisis-edicion
description: Analiza CÓMO está editado un vídeo con ojos de editor profesional (Gemini vía el CLI gemini-api + mediciones con ffmpeg) para entender por qué retiene o se viraliza y pasarle una receta replicable a un editor. Desmonta hook fotograma a fotograma, cadencia y cortes por minuto, cambios de plano y transiciones, zooms, textos y tipografías, animaciones y motion graphics, subtítulos, cuándo habla la persona, b-roll, diseño de sonido y color. Úsala cuando quieran desmontar un Reel, TikTok, Short, anuncio o vídeo de YouTube ("analiza la edición de este vídeo", "por qué funciona este reel", "cómo está editado", "sácame el estilo de edición", "quiero replicar esta edición", "brief para el editor", "compara la edición de estos vídeos"). Archivos locales y URLs (YouTube directo; TikTok/Instagram vía yt-dlp). Requiere el CLI gemini-api con clave y saldo, y ffmpeg: si falta algo, /dup-video:doctor lo diagnostica. NO es para resumir de qué va un vídeo ni para cortarlo o generarlo.
metadata:
  requires: "binary:gemini-api version; binary:ffmpeg -version; binary:ffprobe -version; binary:python>=3.9"
---

# Análisis de edición de vídeo

Convierte un vídeo en ingeniería inversa de su edición: qué se hizo, cuándo, cómo se hizo técnicamente y para qué sirve en retención, más una receta que un editor puede ejecutar sin ver el original.

El script hace todo; no reimplementes llamadas a Gemini a mano:

1. **ffmpeg (local, gratis):** cortes de plano exactos, duración de plano, cortes/min, silencios, un fotograma por plano (`*_storyboard.jpg`) y la hoja del hook: un fotograma cada 0,25 s de los 3 primeros segundos (`*_hook.jpg`).
2. **`gemini-api transcribe`:** transcripción con marcas de tiempo, es decir, cuándo habla la persona, % del vídeo con voz y palabras por minuto.
3. **`gemini-api agent run`:** el vídeo completo a 5 fps (≤ 90 s) en alta resolución + los 5 primeros segundos a 15 fps, anclado en 1 y 2 para que no invente cortes ni frases.

## Paso 0: requisitos

Necesita el CLI `gemini-api` con clave y saldo, `ffmpeg`/`ffprobe` y Python 3.9+. `yt-dlp` solo hace falta para URLs de TikTok/Instagram/X.

- **Primera vez en un equipo, o si el script falla por clave, saldo o un binario:** carga la skill `/dup-video:doctor` y sigue su diagnóstico antes de reintentar.
- La clave la configura siempre el usuario en su propia terminal (`gemini-api configure --interactive`). Nunca la pegues tú ni la pidas en el chat.
- Error 402: el proyecto no tiene saldo. No reintentes; remite al doctor.
- **De dónde salen los vídeos:** de un archivo local (lo ideal: mide cortes y saca storyboard), de una URL de YouTube (va directa a Gemini, sin mediciones salvo `--descargar`) o de una URL pública de TikTok/Instagram/X (se descarga con `yt-dlp`). Las URLs de la biblioteca de anuncios de Meta no son vídeos directos: pide el `.mp4` descargado.

## Paso 1: ejecutar

El script está en `scripts/` dentro del directorio base de esta skill (la ruta que aparece como "Base directory for this skill" al cargarla):

```bash
python "<directorio base>/scripts/analizar_edicion.py" "<archivo-o-url>" \
  [--enfoque "subtítulos y SFX"] [--contexto "1,2 M views en 3 días, nicho fitness, Instagram"]
```

- `--contexto`: pásalo siempre que sepas cómo rindió el vídeo o para qué se analiza. Gemini no ve visualizaciones ni plataforma, y sin eso el "por qué se viraliza" es más débil.
- `--enfoque`: lo que el usuario quiere mirar con más lupa.
- Otros: `--fps N` (súbelo a 8-10 en vídeos de cortes de 2-3 frames), `--resolucion low|medium|high|ultra_high`, `--umbral-escena 0.2` (si faltan cortes) o `0.4` (si cuenta flashes), `--modelo ID` (un Pro afina más tipografías y animaciones), `--sin-hook`, `--sin-transcripcion`, `--out ruta.md`, `--descargar`.
- `--dry-run` mide y valida la petición sin gastar créditos.

Salida: un JSON en stdout con las rutas (`informe`, `storyboard`, `hook`, `transcripcion`) y las cifras clave. El informe `.md` queda junto al vídeo (o en la carpeta actual si era URL).

## Paso 2: comprobar con tus ojos

Lee `*_storyboard.jpg` y `*_hook.jpg` con la herramienta de imágenes. Contrasta con el informe: encuadres, textos literales, tipografía, colores y animación del hook. Si ves una contradicción, corrige el informe con `Edit` antes de entregarlo y di qué corregiste. Para un plano concreto, abre su fotograma en `*_planos/`.

**0 cortes no es un error** en vídeos de motion graphics o plano único: ahí el ritmo lo marcan las animaciones y los textos, no los cortes. Comprueba que el informe lo trate así.

## Paso 3: entregar

En el chat, solo lo esencial:
1. Veredicto: por qué retiene, en 2-3 líneas.
2. Cifras: planos, plano medio, cortes/min, cortes en los 3 primeros s, % con voz, palabras/min.
3. Las 3-5 reglas de edición más replicables.
4. Ruta del informe completo (es el documento que se le pasa al editor).

Preguntas de seguimiento en las 48 h siguientes: reutiliza el archivo subido (el script imprime `files/<id>`) en lugar de volver a subirlo:
`gemini-api analyze -i files/<id> "¿Qué animación usa el texto en 00:12?"`

## Varios vídeos: patrones comunes

"¿Por qué funcionan estos 5 reels?" → ejecuta el script para cada uno (con su `--contexto`) y después sintetiza tú, leyendo los informes, en `comparativa-edicion.md` junto a ellos:

| Vídeo | Rendimiento | Duración | Cortes/min | Plano medio | Tipo de hook | Subtítulos | Zooms | Animaciones | SFX | % voz |

Debajo: lo que se repite en los que mejor funcionan (la señal), lo que solo aparece en uno (ruido) y una **receta unificada** para el editor con el mismo formato que la sección 14 del informe.

## Antes de entregar (pre-flight)

- [ ] Las cifras del chat coinciden con el JSON del script, no con lo que recuerdes.
- [ ] Has mirado storyboard y hoja del hook, y el informe no contradice lo que se ve.
- [ ] La receta tiene parámetros concretos (escalas, segundos, HEX, fuentes), no adjetivos.
- [ ] Tipografías y efectos de 1-2 frames están marcados como aproximados si no son seguros.

## Límites

- La detección de escena no ve los punch-in digitales (son zooms: los identifica Gemini) ni los cambios dentro de una animación continua.
- Con música constante, los silencios medidos no reflejan las pausas de voz: manda la transcripción.
- Las marcas de tiempo de la transcripción son por frase, no por palabra.
- Vídeos de más de 300 MB se suben como copia 1080p (el original no se toca). Los archivos subidos caducan a las 48 h.
- Personalizar el análisis: los prompts están en `prompts/sistema.md` y `prompts/analisis.md` (`{{DATOS}}` es donde el script inyecta mediciones, transcripción, contexto y enfoque).
