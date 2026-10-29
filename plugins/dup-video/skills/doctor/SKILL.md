---
name: doctor
description: Comprueba y explica cómo dejar listo el plugin dup-video. Revisa CLI gemini-api, clave de la API, saldo del proyecto de Gemini, ffmpeg/ffprobe, Python y yt-dlp, y da el paso exacto para arreglar cada fallo. Úsala la primera vez que se instala dup-video, cuando alguien pregunta qué hace falta o cómo configurarlo ("doctor", "configurar dup-video", "no me funciona el análisis de vídeo", "me falta la API key de Gemini"), y siempre que analisis-edicion falle por un requisito (clave, saldo, binario no encontrado).
metadata:
  requires: "binary:python>=3.9"
---

# Doctor de dup-video

## Paso 1: ejecutar el diagnóstico

El script está en `scripts/` dentro del directorio base de esta skill:

```bash
python "<directorio base>/scripts/doctor.py"
```

Hace una llamada mínima a Gemini (modelo lite, una palabra) para comprobar que la clave funciona y que hay saldo. Usa `--sin-llamada` si el usuario no quiere gastar nada.

Muestra la tabla al usuario tal cual: estado, componente y detalle.

## Paso 2: guiar el arreglo

Para cada `FALTA`, da el paso de la sección "Cómo arreglarlo" del propio informe, en orden. Reglas:

- **La clave la configura el usuario en su terminal**, nunca tú ni el chat: `gemini-api configure --interactive` (se guarda en el llavero del sistema). Si pega una clave en el chat, avisa de que ha quedado en el historial y que conviene rotarla en https://aistudio.google.com/apikey.
- **Saldo (402):** solo puede recargarlo el usuario en https://ai.studio/projects. No reintentes.
- **Instalar herramientas** (`winget install Gyan.FFmpeg`, `pip install yt-dlp`): ofrécete a ejecutarlo; tras instalar, el PATH nuevo solo lo ve una terminal nueva.
- **CLI gemini-api ausente:** remite a la documentación oficial de la Gemini API. No inventes un comando de instalación.

Cuando el usuario diga que ha arreglado algo, vuelve a pasar el doctor y confirma con la tabla nueva.

## Requisitos de dup-video (resumen para quien pregunte)

| Componente | Obligatorio | Para qué |
|---|---|---|
| CLI `gemini-api` | Sí | Subir el vídeo, transcribir y analizarlo con Gemini |
| Clave de la API con saldo | Sí | Cada análisis consume tokens del proyecto de Google AI Studio |
| `ffmpeg` y `ffprobe` | Sí | Medir cortes y silencios, y sacar storyboard y hoja del hook |
| Python 3.9+ | Sí | Ejecutar los scripts (solo biblioteca estándar) |
| `yt-dlp` | No | Descargar URLs de TikTok, Instagram o X. YouTube y los archivos locales no lo necesitan |
