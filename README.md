# DespegUP Skills

Plugins de Claude Code para crear anuncios, escribir reels y analizar vídeos con el método de DespegUP. Le pides a Claude lo que necesitas, con tus palabras, y trabaja con nuestro criterio.

## ¿Qué necesitas hacer?

| Quiero… | Instala | Qué te entrega |
|---|---|---|
| Crear una tanda de anuncios | [`dup-anuncios`](#dup-anuncios) | 10 ángulos para aprobar y, después, los guiones |
| Revisar un anuncio o buscar ángulos | [`dup-anuncios`](#dup-anuncios) | Qué falla y cómo reescribirlo, o de 3 a 5 ángulos listos para producir |
| Escribir guiones de reels | [`dup-reels`](#dup-reels) | Tabla de ideas para aprobar, guiones y plan de grabación |
| Saber por qué funciona un vídeo | [`dup-video`](#dup-video) | Informe de la edición y receta para tu editor |

## Instalación

Necesitas [Claude Code](https://claude.com/claude-code) y acceso a este repositorio con tu cuenta de GitHub (inicia sesión en tu ordenador con `gh auth login`).

**1.** Abre Claude Code y añade el catálogo de DespegUP. Solo se hace una vez:

```
/plugin marketplace add DespegUP/despegup-skills
```

**2.** Instala los plugins que vayas a usar:

```
/plugin install dup-anuncios@despegup
```

```
/plugin install dup-reels@despegup
```

```
/plugin install dup-video@despegup
```

**3.** Reinicia Claude Code y haz tu primera petición:

```
Dame 5 ángulos para [tu oferta] dirigidos a [tu cliente ideal]
```

`dup-video` necesita [una configuración previa](#configurar-dup-video). Los otros dos funcionan nada más instalarlos.

## Cómo se usan

Escribe lo que necesitas y Claude elige la herramienta. Si quieres elegirla tú, empieza el mensaje con su comando. Cambia lo que va entre corchetes por tus datos.

### dup-anuncios

**Crear anuncios nuevos** · `/dup-anuncios:dup-fabrica-anuncios`

```
/dup-anuncios:dup-fabrica-anuncios 10 anuncios de captación para [proyecto]
```

```
/dup-anuncios:dup-fabrica-anuncios saca dolores y objeciones de estos comentarios: [pega los comentarios]
```

También prepara variaciones de un anuncio ganador si le pasas los resultados.

**Revisar un anuncio o trabajar un ángulo** · `/dup-anuncios:angulos`

```
/dup-anuncios:angulos audita este anuncio: [pega el guion]
```

```
/dup-anuncios:angulos dame 5 ángulos express para [oferta] dirigidos a [avatar]
```

```
/dup-anuncios:angulos 15 ángulos de retargeting para quien vio la VSL y no compró
```

### dup-reels

**Escribir reels para redes, sin publicidad** · `/dup-reels:dup-fabrica-reels`

```
/dup-reels:dup-fabrica-reels 6 reels para [marca]; habla [persona]; busco alcance y guardados
```

```
/dup-reels:dup-fabrica-reels saca reels de este directo: [pega la transcripción]
```

```
/dup-reels:dup-fabrica-reels revisa este guion: [pega el guion]
```

Entrega guiones: no publica ni programa nada.

### dup-video

**Analizar cómo está editado un vídeo** · `/dup-video:analisis-edicion`

```
/dup-video:analisis-edicion analiza la edición de C:/ruta/reel.mp4, tuvo 1,2 M de visualizaciones en Instagram
```

```
/dup-video:analisis-edicion por qué funciona este vídeo: [enlace de YouTube, TikTok o Instagram]
```

```
/dup-video:analisis-edicion compara la edición de estos 5 reels y dame una receta para el editor
```

Lo mejor es pasarle el archivo del vídeo: el análisis sale más preciso que con un enlace.

## Para que el resultado sea mejor

- **Cuenta a quién te diriges y qué vendes.** Si falta algo importante, Claude te lo pregunta antes de escribir.
- **Aporta pruebas reales:** testimonios, casos, cifras o garantía.
- **Guarda la información en la carpeta del proyecto** (avatar, oferta, marca) y no tendrás que repetirla.
- **Revisa los corchetes.** `[suposición]` y `[DATO: …, pendiente]` marcan lo que tienes que confirmar o completar antes de publicar.

## Configurar dup-video

Se hace una vez por ordenador. Cada análisis usa la API de Gemini y **gasta saldo de tu cuenta de Google AI Studio**.

1. Instala `gemini-api`, la herramienta de terminal oficial de la API de Gemini.
2. Crea una clave en [Google AI Studio](https://aistudio.google.com/apikey) y comprueba que el proyecto tiene saldo.
3. Guarda la clave desde tu terminal con `gemini-api configure --interactive`. **No la pegues nunca en el chat.**
4. Instala `ffmpeg`. En Windows: `winget install Gyan.FFmpeg`. Necesitas también Python 3.9 o superior.
5. Solo para enlaces de TikTok o Instagram: `pip install yt-dlp`.
6. Abre una terminal nueva, entra en Claude Code y comprueba que está todo listo:

```
/dup-video:doctor
```

Si falta algo, te dice qué es y cómo arreglarlo.

## Si algo no funciona

| Qué pasa | Qué hacer |
|---|---|
| No puedes añadir el catálogo | Comprueba que ves este repositorio con tu cuenta de GitHub y ejecuta `gh auth login` |
| No aparecen los comandos | Reinicia Claude Code y mira en `/plugin` si el plugin está instalado |
| Falla el análisis de vídeo | Ejecuta `/dup-video:doctor` |
| Quieres la última versión | En la terminal, ejecuta `claude plugin marketplace update despegup` y después `claude plugin update dup-anuncios@despegup` (o el plugin que uses). Reinicia Claude Code |

---

🔒 Repositorio privado: contiene metodología de formación de pago. No lo compartas fuera del equipo.

¿Editas los plugins? Consulta [MANTENIMIENTO.md](MANTENIMIENTO.md).
