#!/usr/bin/env python3
"""Análisis de edición de vídeo con ojos de editor (gemini-api CLI + ffmpeg).

Tres capas:
  1. Mediciones objetivas con ffmpeg: formato, cortes de plano, duración de plano,
     cortes por minuto, silencios, storyboard (un fotograma por plano) y hoja del
     hook (un fotograma cada 0,25 s en los 3 primeros segundos).
  2. Transcripción con marcas de tiempo (gemini-api transcribe): cuándo habla la
     persona, palabras por minuto y % del vídeo con voz.
  3. Análisis multimodal (gemini-api agent run) con el vídeo completo muestreado a
     varios fps + los 5 primeros segundos a 15 fps, anclado en 1 y 2.

Uso:
    python analizar_edicion.py <archivo-o-url> [--enfoque "..."] [--contexto "..."]
        [--fps N] [--resolucion low|medium|high|ultra_high] [--modelo ID]
        [--out informe.md] [--umbral-escena 0.3] [--sin-transcripcion]
        [--sin-hook] [--descargar] [--dry-run]

Requiere: gemini-api (CLI oficial de la Gemini API, con clave configurada),
ffmpeg/ffprobe en el PATH y, para URLs que no sean de YouTube, yt-dlp.
Solo biblioteca estándar de Python.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except Exception:
        pass

SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROMPTS_DIR = os.path.join(SKILL_DIR, "prompts")
FILES_BASE = "https://generativelanguage.googleapis.com/v1beta/"
YOUTUBE_HINTS = ("youtube.com/", "youtu.be/")
MIME = {".mp4": "video/mp4", ".mov": "video/mov", ".webm": "video/webm",
        ".avi": "video/avi", ".mpeg": "video/mpeg", ".mpg": "video/mpg",
        ".wmv": "video/wmv", ".flv": "video/x-flv", ".3gp": "video/3gpp"}
PROXY_SI_MAYOR_DE_MB = 300   # por encima, se sube una copia 1080p ligera
HOOK_SEGUNDOS = 5
HOOK_FPS = 15


# --------------------------------------------------------------------------- #
# Utilidades
# --------------------------------------------------------------------------- #

def log(msg):
    print(msg, file=sys.stderr, flush=True)


def fail(msg, code=1):
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(code)


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def fmt_ts(seconds):
    m, s = divmod(max(seconds or 0.0, 0.0), 60)
    return f"{int(m):02d}:{s:04.1f}"


def parse_ts(value):
    """'mm:ss', 'hh:mm:ss', con o sin decimales -> segundos."""
    try:
        parts = [float(p) for p in str(value).strip().split(":")]
    except ValueError:
        return None
    total = 0.0
    for p in parts:
        total = total * 60 + p
    return total


def is_url(v):
    return v.startswith(("http://", "https://"))


def is_youtube(v):
    return is_url(v) and any(h in v for h in YOUTUBE_HINTS)


def find_gemini():
    exe = shutil.which("gemini-api")
    if exe:
        return exe
    fallback = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs",
                            "gemini-api", "gemini-api.exe")
    if os.path.isfile(fallback):
        return fallback
    fail("no encuentro el CLI gemini-api. Instálalo (https://ai.google.dev/gemini-api/docs) "
         "y configura la clave con: gemini-api configure --interactive (diagnóstico: /dup-video:doctor)")


def gemini(exe, args):
    proc = run([exe] + args)
    if proc.returncode != 0:
        explain_gemini_error(proc)
    return proc.stdout


def explain_gemini_error(proc):
    raw = (proc.stdout or "") + (proc.stderr or "")
    if "prepayment credits are depleted" in raw or '"status_code": 402' in raw:
        fail("el proyecto de Gemini no tiene saldo (402). Recarga créditos en "
             "https://ai.studio/projects y vuelve a lanzar el análisis (diagnóstico: /dup-video:doctor).")
    if proc.returncode == 3 or "No API key" in raw:
        fail("gemini-api no tiene clave válida. Ejecuta en una terminal propia: "
             "gemini-api configure --interactive (diagnóstico: /dup-video:doctor)")
    fail(f"gemini-api falló (código {proc.returncode}):\n{raw[-2000:]}")


def load_prompt(name):
    path = os.path.join(PROMPTS_DIR, name)
    with open(path, encoding="utf-8") as fh:
        return fh.read()


# --------------------------------------------------------------------------- #
# Fuente: descarga y proxy
# --------------------------------------------------------------------------- #

def download(url, workdir):
    cmd = None
    if shutil.which("yt-dlp"):
        cmd = [shutil.which("yt-dlp")]
    elif run([sys.executable, "-m", "yt_dlp", "--version"]).returncode == 0:
        cmd = [sys.executable, "-m", "yt_dlp"]
    if not cmd:
        fail("para esta URL hace falta yt-dlp. Instálalo con: pip install yt-dlp "
             "(o descarga el vídeo y pásame el archivo).")
    log(f"Descargando con yt-dlp: {url}")
    proc = run(cmd + ["-f", "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/bv*+ba/b",
                      "--merge-output-format", "mp4", "--no-playlist",
                      "-o", os.path.join(workdir, "%(id)s.%(ext)s"), url])
    if proc.returncode != 0:
        fail(f"yt-dlp no pudo descargar el vídeo (¿privado o requiere sesión?):\n"
             f"{proc.stderr[-1500:]}")
    files = [os.path.join(workdir, f) for f in os.listdir(workdir)
             if f.lower().endswith((".mp4", ".mov", ".webm", ".mkv"))]
    if not files:
        fail("yt-dlp terminó pero no encuentro el archivo descargado.")
    return max(files, key=os.path.getsize)


def make_proxy(path, workdir):
    """Copia ligera (lado largo 1920, H.264) para no subir archivos enormes."""
    out = os.path.join(workdir, "proxy.mp4")
    log("El archivo es grande: creo una copia 1080p para subirla ...")
    proc = run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", path,
                "-vf", "scale='if(gt(iw,ih),min(1920,iw),-2)':'if(gt(iw,ih),-2,min(1920,ih))'",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
                "-c:a", "aac", "-b:a", "128k", out])
    if proc.returncode != 0 or not os.path.isfile(out):
        fail(f"ffmpeg no pudo crear la copia ligera:\n{proc.stderr[-1500:]}")
    return out


# --------------------------------------------------------------------------- #
# Mediciones con ffmpeg
# --------------------------------------------------------------------------- #

def probe(path):
    proc = run(["ffprobe", "-v", "error", "-print_format", "json",
                "-show_format", "-show_streams", path])
    if proc.returncode != 0:
        return {}
    data = json.loads(proc.stdout or "{}")
    info = {"duration": float(data.get("format", {}).get("duration", 0) or 0)}
    for st in data.get("streams", []):
        if st.get("codec_type") == "video" and "width" not in info:
            w, h = int(st.get("width", 0)), int(st.get("height", 0))
            rot = 0
            for sd in st.get("side_data_list", []) or []:
                if "rotation" in sd:
                    rot = abs(int(sd["rotation"]))
            if rot in (90, 270):
                w, h = h, w
            info["width"], info["height"] = w, h
            num, _, den = (st.get("avg_frame_rate") or "0/1").partition("/")
            try:
                info["fps"] = round(float(num) / float(den or 1), 2)
            except (ZeroDivisionError, ValueError):
                info["fps"] = 0
        if st.get("codec_type") == "audio":
            info["has_audio"] = True
    return info


def aspect_label(w, h):
    if not w or not h:
        return "desconocido"
    r = w / h
    for label, val in (("9:16 vertical", 9 / 16), ("4:5 vertical", 4 / 5),
                       ("1:1 cuadrado", 1.0), ("16:9 horizontal", 16 / 9)):
        if abs(r - val) < 0.03:
            return label
    return f"{r:.2f}:1"


def detect_cuts(path, threshold):
    proc = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-an",
                "-vf", f"scale=320:-2,select='gt(scene,{threshold})',showinfo",
                "-f", "null", "-"])
    cleaned = []
    for t in sorted(float(m) for m in re.findall(r"pts_time:([0-9.]+)", proc.stderr)):
        if not cleaned or t - cleaned[-1] > 0.25:   # flashes de 2-3 frames
            cleaned.append(t)
    return cleaned


def detect_silences(path, noise_db=-35, min_dur=0.3):
    proc = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn",
                "-af", f"silencedetect=noise={noise_db}dB:d={min_dur}",
                "-f", "null", "-"])
    starts = [float(x) for x in re.findall(r"silence_start: ([0-9.]+)", proc.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([0-9.]+)", proc.stderr)]
    return [(s, ends[i] if i < len(ends) else None) for i, s in enumerate(starts)]


def grab(path, t, dest, width=480):
    return run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                "-ss", f"{t:.2f}", "-i", path, "-frames:v", "1",
                "-vf", f"scale={width}:-2", "-q:v", "3", dest]).returncode == 0


def contact_sheet(pattern, dest, n, cols=6):
    cols = min(cols, n)
    rows = -(-n // cols)
    run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", pattern,
         "-vf", f"scale=240:-2,tile={cols}x{rows}:padding=6:margin=6:color=white",
         "-frames:v", "1", "-q:v", "3", dest])
    return dest if os.path.isfile(dest) else None


def storyboard(path, cuts, duration, out_dir, stem, max_frames=60):
    frames_dir = os.path.join(out_dir, f"{stem}_planos")
    os.makedirs(frames_dir, exist_ok=True)
    starts = [0.0] + cuts
    if len(starts) > max_frames:
        step = len(starts) / max_frames
        starts = [starts[int(i * step)] for i in range(max_frames)]
    saved = []
    for i, t in enumerate(starts, start=1):
        nxt = starts[i] if i < len(starts) else duration
        at = min(t + 0.25, t + max((nxt - t) / 2, 0))   # dentro del plano
        name = f"plano_{i:03d}.jpg"
        if grab(path, at, os.path.join(frames_dir, name)):
            saved.append((name, t))
    sheet = None
    if saved:
        sheet = contact_sheet(os.path.join(frames_dir, "plano_%03d.jpg"),
                              os.path.join(out_dir, f"{stem}_storyboard.jpg"), len(saved))
    return {"dir": frames_dir, "frames": saved, "sheet": sheet}


def hook_sheet(path, duration, out_dir, stem, seconds=3.0, step=0.25):
    hook_dir = os.path.join(out_dir, f"{stem}_hook")
    os.makedirs(hook_dir, exist_ok=True)
    n = 0
    t = 0.0
    while t < min(seconds, max(duration - 0.05, 0)):
        n += 1
        grab(path, t, os.path.join(hook_dir, f"hook_{n:03d}.jpg"))
        t += step
    if not n:
        return None
    return contact_sheet(os.path.join(hook_dir, "hook_%03d.jpg"),
                         os.path.join(out_dir, f"{stem}_hook.jpg"), n)


def local_metrics(path, threshold):
    info = probe(path)
    dur = info.get("duration", 0.0)
    log("Midiendo cortes de plano con ffmpeg ...")
    cuts = [c for c in detect_cuts(path, threshold) if 0.1 < c < dur - 0.1]
    bounds = [0.0] + cuts + [dur]
    shots = [round(b - a, 2) for a, b in zip(bounds, bounds[1:]) if b - a > 0]
    srt = sorted(shots)
    m = {
        "info": info, "aspect": aspect_label(info.get("width", 0), info.get("height", 0)),
        "cuts": cuts, "n_shots": len(shots),
        "asl": round(sum(shots) / len(shots), 2) if shots else 0,
        "median_shot": srt[len(srt) // 2] if srt else 0,
        "min_shot": min(shots) if shots else 0, "max_shot": max(shots) if shots else 0,
        "cuts_per_min": round(len(cuts) / (dur / 60), 1) if dur else 0,
        "first_cut": cuts[0] if cuts else None,
        "cuts_3s": sum(1 for c in cuts if c <= 3),
        "cuts_10s": sum(1 for c in cuts if c <= 10),
    }
    if info.get("has_audio"):
        log("Midiendo silencios ...")
        sil = detect_silences(path)
        total = sum(((e if e is not None else dur) - s) for s, e in sil)
        m["silences"] = sil
        m["sound_ratio"] = round(100 * (1 - total / dur), 1) if dur else 0
        m["longest_silence"] = round(max((((e if e is not None else dur) - s)
                                          for s, e in sil), default=0), 2)
    return m


def metrics_md(m, threshold):
    info = m["info"]
    lines = [
        f"- Duración: {info.get('duration', 0):.1f} s · Formato: {m['aspect']} "
        f"({info.get('width', '?')}×{info.get('height', '?')}) · {info.get('fps', '?')} fps",
        f"- Planos: {m['n_shots']} · Cortes: {len(m['cuts'])} · Cortes/min: {m['cuts_per_min']}",
        f"- Duración de plano — media {m['asl']} s · mediana {m['median_shot']} s · "
        f"mín {m['min_shot']} s · máx {m['max_shot']} s",
        f"- Primer corte: {fmt_ts(m['first_cut']) if m['first_cut'] is not None else 'ninguno'} · "
        f"cortes en los 3 primeros s: {m['cuts_3s']} · en los 10 primeros s: {m['cuts_10s']}",
    ]
    if "sound_ratio" in m:
        lines.append(f"- Audio con sonido el {m['sound_ratio']}% del tiempo · silencios > 0,3 s: "
                     f"{len(m['silences'])} · silencio más largo: {m['longest_silence']} s")
    lines.append(f"- Detección de escena con umbral {threshold}: los punch-in digitales no cuentan "
                 "como corte y, con música de fondo constante, los silencios no reflejan las pausas de voz.")
    if m["cuts"]:
        lines.append("- Cortes (MM:SS.d): " + ", ".join(fmt_ts(c) for c in m["cuts"][:200]))
    return "\n".join(lines)


# --------------------------------------------------------------------------- #
# Transcripción: cuándo habla la persona
# --------------------------------------------------------------------------- #

def transcribe(exe, file_ref, out_path, model):
    log("Transcribiendo con marcas de tiempo ...")
    args = ["transcribe", "-i", file_ref, "--format", "json", "--out", out_path]
    if model:
        args += ["-m", model]
    gemini(exe, args)
    return load_transcript(out_path)


def load_transcript(path):
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    segs = []
    for s in data.get("segments", []) if isinstance(data, dict) else []:
        a, b = parse_ts(s.get("start_time")), parse_ts(s.get("end_time"))
        if a is None or b is None:
            continue
        segs.append({"start": a, "end": max(b, a), "speaker": s.get("speaker", ""),
                     "text": (s.get("content") or "").strip()})
    return segs


def speech_stats(segs, duration):
    merged = []                     # los segmentos pueden solaparse: unir antes de sumar
    for a, b in sorted((s["start"], s["end"]) for s in segs):
        if duration:
            a, b = min(a, duration), min(b, duration)   # marcas redondeadas al segundo
        if merged and a <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b])
    talk = sum(b - a for a, b in merged)
    words = sum(len(s["text"].split()) for s in segs)
    return {
        "talk_s": round(talk, 1),
        "talk_pct": round(100 * talk / duration, 1) if duration else None,
        "words": words,
        "wpm": round(words / (talk / 60)) if talk else 0,
        "first_word": segs[0]["start"] if segs else None,
        "speakers": sorted({s["speaker"] for s in segs if s["speaker"]}),
    }


def transcript_md(segs):
    return "\n".join(f"[{fmt_ts(s['start'])}–{fmt_ts(s['end'])}] "
                     f"{(s['speaker'] + ': ') if s['speaker'] else ''}{s['text']}" for s in segs)


# --------------------------------------------------------------------------- #
# Análisis con gemini-api agent run
# --------------------------------------------------------------------------- #

def auto_fps(duration):
    if not duration:
        return 2
    if duration <= 90:
        return 5
    if duration <= 300:
        return 2
    return 1


def auto_resolution(duration):
    if duration and duration <= 90:
        return "high"        # leer tipografías
    if duration and duration > 600:
        return "low"
    return "medium"


def video_block(uri, mime, fps, resolution, start=None, end=None):
    proc = {"type": "static", "fps": fps}
    if start is not None:
        proc["start_offset"] = f"{start:g}s"
    if end is not None:
        proc["end_offset"] = f"{end:g}s"
    block = {"type": "video", "uri": uri, "processing": proc, "resolution": resolution}
    if mime:
        block["mime_type"] = mime
    return block


def extract_text(stdout):
    """Texto de la respuesta de agent run (--output-format json), con red de seguridad."""
    try:
        data = json.loads(stdout)
    except (json.JSONDecodeError, TypeError):
        return stdout.strip()
    # Formato observado (gemini-api 0.4.4): steps[] con type "thought" y "model_output".
    steps = data.get("steps") if isinstance(data, dict) else None
    if isinstance(steps, list):
        texts = [c.get("text", "") for s in steps
                 if isinstance(s, dict) and s.get("type") == "model_output"
                 for c in s.get("content", []) if isinstance(c, dict) and c.get("type") == "text"]
        if any(texts):
            return "\n".join(t for t in texts if t).strip()
    outputs = data.get("outputs") if isinstance(data, dict) else None
    if isinstance(outputs, list):
        texts = [o.get("text", "") for o in outputs
                 if isinstance(o, dict) and o.get("type", "text") == "text"]
        if any(texts):
            return "\n".join(t for t in texts if t).strip()
    for key in ("text", "output_text", "answer"):
        if isinstance(data, dict) and isinstance(data.get(key), str):
            return data[key].strip()
    return ""


def usage_of(stdout):
    try:
        u = json.loads(stdout).get("usage", {})
    except (json.JSONDecodeError, AttributeError, TypeError):
        return None
    return {"entrada": u.get("total_input_tokens"), "salida": u.get("total_output_tokens"),
            "razonamiento": u.get("total_thought_tokens")} if u else None


def main():
    p = argparse.ArgumentParser(description="Análisis de edición de vídeo (gemini-api + ffmpeg).")
    p.add_argument("source", help="Archivo local o URL (YouTube directo; TikTok/IG/otros vía yt-dlp)")
    p.add_argument("--enfoque", default="", help="Aspecto a analizar con más profundidad")
    p.add_argument("--contexto", default="",
                   help="Datos del vídeo que Gemini no ve: visualizaciones, plataforma, nicho, objetivo")
    p.add_argument("--modelo", default=os.environ.get("GEMINI_MODEL", ""),
                   help="Modelo (por defecto el del CLI, gemini-3.8-flash)")
    p.add_argument("--fps", type=float, default=None,
                   help="Muestreo del vídeo completo (auto: 5 si ≤90 s, 2 si ≤5 min, 1 si más)")
    p.add_argument("--resolucion", choices=["low", "medium", "high", "ultra_high"], default=None,
                   help="Detalle por fotograma (auto: high si ≤90 s, low si >10 min)")
    p.add_argument("--umbral-escena", type=float, default=0.3,
                   help="Sensibilidad de cortes (más bajo = más cortes)")
    p.add_argument("--out", default=None, help="Ruta del informe .md (por defecto junto al vídeo)")
    p.add_argument("--sin-transcripcion", action="store_true")
    p.add_argument("--sin-hook", action="store_true", help="No mandar el bloque extra del hook a 15 fps")
    p.add_argument("--descargar", action="store_true",
                   help="Descargar también URLs de YouTube para medir cortes y sacar storyboard")
    p.add_argument("--dry-run", action="store_true",
                   help="Medir y preparar la petición sin llamar a Gemini (no gasta créditos)")
    p.add_argument("--desde-respuesta", default=None, metavar="JSON",
                   help="Montar el informe con una respuesta cruda ya guardada (no llama a Gemini)")
    args = p.parse_args()
    reuse = None
    if args.desde_respuesta:
        with open(args.desde_respuesta, encoding="utf-8") as fh:
            reuse = fh.read()

    exe = find_gemini()
    have_ffmpeg = bool(shutil.which("ffmpeg") and shutil.which("ffprobe"))
    tmp = tempfile.mkdtemp(prefix="dup_edicion_")

    # 1) Fuente ------------------------------------------------------------- #
    src = args.source
    local = None
    if is_url(src):
        if not (is_youtube(src) and not args.descargar):
            local = download(src, tmp)
    else:
        if not os.path.isfile(src):
            fail(f"no encuentro el archivo: {src}")
        local = os.path.abspath(src)

    if local and not is_url(src):
        out_dir, stem = os.path.dirname(local), os.path.splitext(os.path.basename(local))[0]
    else:
        out_dir = os.getcwd()
        stem = "video_" + re.sub(r"[^A-Za-z0-9_-]+", "", src.rstrip("/").split("/")[-1].split("?")[0])[-30:]
    out_path = os.path.abspath(args.out or os.path.join(out_dir, f"{stem}_analisis-edicion.md"))
    out_dir = os.path.dirname(out_path)

    # 2) Mediciones locales -------------------------------------------------- #
    metrics = story = hook_img = None
    if local and have_ffmpeg:
        metrics = local_metrics(local, args.umbral_escena)
        log("Extrayendo storyboard y hoja del hook ...")
        story = storyboard(local, metrics["cuts"], metrics["info"].get("duration", 0), out_dir, stem)
        hook_img = hook_sheet(local, metrics["info"].get("duration", 0), out_dir, stem)
    elif local:
        log("Aviso: sin ffmpeg/ffprobe en el PATH; sigo sin mediciones (winget install Gyan.FFmpeg).")

    duration = metrics["info"].get("duration", 0) if metrics else 0
    if not duration and "/shorts/" in src:
        duration_hint = 60          # Shorts: muestreo de vídeo corto aunque no se haya medido
    else:
        duration_hint = duration
    fps = args.fps or auto_fps(duration_hint)
    res = args.resolucion or auto_resolution(duration_hint)

    # 3) Subida ------------------------------------------------------------- #
    if local:
        upload_path = local
        if have_ffmpeg and os.path.getsize(local) > PROXY_SI_MAYOR_DE_MB * 1024 * 1024:
            upload_path = make_proxy(local, tmp)
        mime = MIME.get(os.path.splitext(upload_path)[1].lower(), "video/mp4")
        if args.dry_run or reuse:
            file_ref, uri = "files/dryrun0000", FILES_BASE + "files/dryrun0000"
        else:
            log(f"Subiendo {os.path.basename(upload_path)} a Gemini ...")
            out = gemini(exe, ["files", "upload", upload_path, "--wait", "--wait-timeout", "10m"])
            found = re.findall(r"files/[A-Za-z0-9_-]+", out)
            if not found:
                fail(f"no pude leer el identificador del archivo subido:\n{out[-500:]}")
            file_ref = found[-1]
            uri = FILES_BASE + file_ref
    else:
        file_ref, uri, mime = None, src, None   # YouTube por URI

    # 4) Transcripción ------------------------------------------------------ #
    segs, stats = [], None
    has_audio = metrics["info"].get("has_audio", True) if metrics else True
    tr_path = os.path.join(out_dir, f"{stem}_transcripcion.json")
    if reuse and os.path.isfile(tr_path):
        segs = load_transcript(tr_path)
    elif file_ref and has_audio and not args.sin_transcripcion and not args.dry_run:
        segs = transcribe(exe, file_ref, tr_path, args.modelo)
    stats = speech_stats(segs, duration) if segs else None

    # 5) Prompt y petición -------------------------------------------------- #
    bloques = []
    if metrics:
        bloques.append("MEDICIONES OBJETIVAS (ffmpeg sobre el archivo original; son la verdad "
                       "para la línea de tiempo y la cadencia):\n" + metrics_md(metrics, args.umbral_escena))
        if metrics.get("silences"):
            bloques.append("Silencios de audio (inicio-fin): " + ", ".join(
                f"{fmt_ts(s)}-{fmt_ts(e) if e is not None else 'fin'}" for s, e in metrics["silences"][:150]))
    else:
        bloques.append("No hay mediciones objetivas: estima cortes y cadencia y marca esas cifras como aproximadas.")
    if segs:
        st = stats
        bloques.append(
            f"TRANSCRIPCIÓN CON MARCAS DE TIEMPO (la verdad para saber cuándo habla la persona; "
            f"voz el {st['talk_pct']}% del vídeo, ~{st['wpm']} palabras/min, primera palabra en "
            f"{fmt_ts(st['first_word'])}):\n" + transcript_md(segs))
    use_hook = bool(local) and not args.sin_hook and (not duration or duration > HOOK_SEGUNDOS)
    if use_hook:
        bloques.append(f"El SEGUNDO vídeo adjunto son los primeros {HOOK_SEGUNDOS} s del mismo vídeo a "
                       f"{HOOK_FPS} fps: úsalo para el hook fotograma a fotograma.")
    if args.contexto:
        bloques.append(f"CONTEXTO QUE NO SE VE EN EL VÍDEO (rendimiento, plataforma, nicho): {args.contexto}")
    if args.enfoque:
        bloques.append(f"PRESTA ESPECIAL ATENCIÓN A: {args.enfoque}")

    prompt = load_prompt("analisis.md").replace("{{DATOS}}", "\n\n".join(bloques))
    inputs = [video_block(uri, mime, fps, res)]
    if use_hook:
        inputs.append(video_block(uri, mime, HOOK_FPS, "high", 0, HOOK_SEGUNDOS))
    inputs.append({"type": "text", "text": prompt})
    body = {"system_instruction": load_prompt("sistema.md"), "input": inputs,
            "generation_config": {"thinking_level": "high"}}
    body_path = os.path.join(tmp, "peticion.json")
    with open(body_path, "w", encoding="utf-8") as fh:
        json.dump(body, fh, ensure_ascii=False)

    run_args = ["agent", "run", "--body", f"@{body_path}", "--stream=false", "--output-format", "json"]
    if args.modelo:
        run_args += ["-m", args.modelo]
    if args.dry_run:
        proc = run([exe] + run_args + ["--dry-run"])
        print(proc.stdout + proc.stderr)
        log(f"\n[dry-run] Petición en {body_path}. No se ha llamado a Gemini.")
        return

    if reuse:
        proc = subprocess.CompletedProcess([], 0, stdout=reuse, stderr="")
    else:
        log(f"Analizando la edición a {fps} fps, resolución {res}"
            + (f" + hook a {HOOK_FPS} fps" if use_hook else "") + " ...")
        proc = run([exe] + run_args)
    if proc.returncode != 0 and use_hook:
        log("La petición con el bloque del hook falló; reintento solo con el vídeo completo ...")
        body["input"] = [inputs[0], inputs[-1]]
        body["input"][-1]["text"] = prompt.replace(
            f"El SEGUNDO vídeo adjunto son los primeros {HOOK_SEGUNDOS} s del mismo vídeo a "
            f"{HOOK_FPS} fps: úsalo para el hook fotograma a fotograma.", "")
        with open(body_path, "w", encoding="utf-8") as fh:
            json.dump(body, fh, ensure_ascii=False)
        use_hook = False
        proc = run([exe] + run_args)
    if proc.returncode != 0:
        explain_gemini_error(proc)
    text = extract_text(proc.stdout)
    if not text:
        raw_path = os.path.join(out_dir, f"{stem}_respuesta-cruda.json")
        with open(raw_path, "w", encoding="utf-8") as fh:
            fh.write(proc.stdout)
        fail(f"Gemini no devolvió texto legible. Respuesta cruda guardada en {raw_path}")

    # 6) Informe ------------------------------------------------------------ #
    title = os.path.basename(local) if local and not is_url(src) else src
    head = [f"# Análisis de edición — {title}", "",
            f"_gemini-api · {args.modelo or 'modelo por defecto del CLI'} · vídeo completo a {fps} fps, "
            f"resolución {res}" + (f" · hook 0-{HOOK_SEGUNDOS} s a {HOOK_FPS} fps" if use_hook else "") + "_", ""]
    if metrics:
        head += ["## Métricas medidas (ffmpeg, objetivas)", "", metrics_md(metrics, args.umbral_escena), ""]
    if stats:
        head += ["## Voz (transcripción con marcas de tiempo)", "",
                 f"- Habla el {stats['talk_pct']}% del vídeo ({stats['talk_s']} s) · ~{stats['wpm']} palabras/min · "
                 f"primera palabra en {fmt_ts(stats['first_word'])}"
                 + (f" · voces: {', '.join(stats['speakers'])}" if stats["speakers"] else ""),
                 f"- Transcripción completa: `{stem}_transcripcion.json`", ""]
    if story and story["frames"]:
        head += ["## Storyboard", ""]
        if story["sheet"]:
            head.append(f"- Un fotograma por plano: `{os.path.basename(story['sheet'])}`")
        if hook_img:
            head.append(f"- Hook (0-3 s, un fotograma cada 0,25 s): `{os.path.basename(hook_img)}`")
        head.append(f"- Fotogramas sueltos en `{os.path.basename(story['dir'])}/`: "
                    + ", ".join(f"{n} = {fmt_ts(t)}" for n, t in story["frames"][:60]))
        head.append("")
    report = "\n".join(head) + "\n" + text + "\n"
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(report)

    print(json.dumps({
        "informe": out_path,
        "storyboard": story["sheet"] if story else None,
        "hook": hook_img,
        "transcripcion": os.path.join(out_dir, f"{stem}_transcripcion.json") if segs else None,
        "duracion_s": round(duration, 1) if duration else None,
        "planos": metrics["n_shots"] if metrics else None,
        "cortes_por_min": metrics["cuts_per_min"] if metrics else None,
        "plano_medio_s": metrics["asl"] if metrics else None,
        "cortes_3s": metrics["cuts_3s"] if metrics else None,
        "voz_pct": stats["talk_pct"] if stats else None,
        "palabras_min": stats["wpm"] if stats else None,
        "tokens": usage_of(proc.stdout),
    }, ensure_ascii=False, indent=2))
    if file_ref and not reuse:
        log(f"Archivo en Gemini: {file_ref} (caduca en 48 h; reutilizable para preguntas de seguimiento)")
    shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
