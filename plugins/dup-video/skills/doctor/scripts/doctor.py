#!/usr/bin/env python3
"""Diagnóstico de dup-video: comprueba que todo lo que necesita analisis-edicion
está instalado y configurado, y dice cómo arreglar lo que falte.

Uso:
    python doctor.py [--sin-llamada]

Por defecto hace UNA llamada mínima a Gemini (modelo lite, una palabra) para
comprobar que la clave funciona y que el proyecto tiene saldo. --sin-llamada la omite.
Sale con código 0 si todo lo obligatorio está bien y 1 si falta algo.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")
    except Exception:
        pass

OK, AVISO, FALLO = "OK", "AVISO", "FALTA"


def run(cmd, timeout=60):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return subprocess.CompletedProcess(cmd, 1, stdout="", stderr=str(exc))


def find_gemini():
    exe = shutil.which("gemini-api")
    if exe:
        return exe
    fallback = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs",
                            "gemini-api", "gemini-api.exe")
    return fallback if os.path.isfile(fallback) else None


def main():
    p = argparse.ArgumentParser(description="Diagnóstico de dup-video")
    p.add_argument("--sin-llamada", action="store_true",
                   help="No hacer la llamada de prueba a Gemini (no comprueba saldo)")
    args = p.parse_args()
    rows = []   # (estado, qué, detalle, cómo arreglarlo)

    # Python
    v = sys.version_info
    rows.append((OK if v >= (3, 9) else FALLO, "Python", f"{v.major}.{v.minor}.{v.micro}",
                 "" if v >= (3, 9) else "Instala Python 3.9 o superior"))

    # gemini-api
    exe = find_gemini()
    if not exe:
        rows.append((FALLO, "CLI gemini-api", "no encontrado en el PATH ni en %LOCALAPPDATA%\\Programs\\gemini-api",
                     "Instala el CLI oficial de la Gemini API (https://ai.google.dev/gemini-api/docs) "
                     "y comprueba que `gemini-api version` responde en una terminal nueva"))
    else:
        ver = run([exe, "version"]).stdout.strip().splitlines()
        rows.append((OK, "CLI gemini-api", f"{ver[0] if ver else '?'} · {exe}", ""))

        # Clave
        who = run([exe, "whoami"])
        line = next((l for l in who.stdout.splitlines() if "--api-key" in l), "")
        has_key = bool(line) and "unset" not in line
        if has_key or os.environ.get("GEMINI_API_KEY"):
            origen = "variable GEMINI_API_KEY" if os.environ.get("GEMINI_API_KEY") else \
                (re.search(r"\[(\w+)\s*\]", line).group(1) if re.search(r"\[(\w+)\s*\]", line) else "configurada")
            rows.append((OK, "Clave de la API", f"configurada ({origen})", ""))
        else:
            has_key = False
            rows.append((FALLO, "Clave de la API", "sin configurar",
                         "1) Crea una clave en https://aistudio.google.com/apikey  "
                         "2) En TU terminal (no en el chat): gemini-api configure --interactive  "
                         "3) Comprueba con: gemini-api whoami"))

        # Saldo / llamada real
        if has_key and not args.sin_llamada:
            r = run([exe, "agent", "run", "Responde solo: ok", "-m", "gemini-flash-lite-latest",
                     "--stream=false", "--output-format", "json"], timeout=90)
            raw = (r.stdout or "") + (r.stderr or "")
            if r.returncode == 0:
                rows.append((OK, "Llamada a Gemini", "la clave funciona y hay saldo", ""))
            elif "prepayment credits are depleted" in raw or '"status_code": 402' in raw:
                rows.append((FALLO, "Saldo de Gemini", "sin créditos (error 402)",
                             "Recarga en https://ai.studio/projects (proyecto de la clave) y vuelve a pasar el doctor"))
            elif r.returncode == 3:
                rows.append((FALLO, "Llamada a Gemini", "la clave no es válida o no tiene permisos",
                             "Crea otra clave y vuelve a ejecutar en tu terminal: gemini-api configure --interactive"))
            else:
                msg = ""
                try:
                    msg = json.loads(r.stdout).get("message", "")
                except (json.JSONDecodeError, AttributeError):
                    msg = raw.strip().splitlines()[-1] if raw.strip() else ""
                rows.append((FALLO, "Llamada a Gemini", f"error {r.returncode}: {msg[:160]}",
                             "Revisa el mensaje; si es de red, vuelve a intentarlo"))
        elif has_key:
            rows.append((AVISO, "Saldo de Gemini", "no comprobado (--sin-llamada)", ""))

    # ffmpeg / ffprobe
    for tool in ("ffmpeg", "ffprobe"):
        path = shutil.which(tool)
        if path and run([path, "-version"]).returncode == 0:
            first = run([path, "-version"]).stdout.splitlines()[0][:60]
            rows.append((OK, tool, first, ""))
        else:
            rows.append((FALLO, tool, "no encontrado",
                         "Windows: winget install Gyan.FFmpeg · macOS: brew install ffmpeg "
                         "(después abre una terminal nueva)"))

    # yt-dlp (opcional)
    if shutil.which("yt-dlp"):
        rows.append((OK, "yt-dlp", run(["yt-dlp", "--version"]).stdout.strip(), ""))
    elif run([sys.executable, "-m", "yt_dlp", "--version"]).returncode == 0:
        rows.append((OK, "yt-dlp", "módulo de Python", ""))
    else:
        rows.append((AVISO, "yt-dlp (opcional)", "no instalado: solo hace falta para URLs de TikTok/Instagram/X",
                     f"{os.path.basename(sys.executable)} -m pip install yt-dlp"))

    # Informe
    print("# Doctor de dup-video\n")
    print("| Estado | Componente | Detalle |")
    print("|---|---|---|")
    for st, what, detail, _ in rows:
        print(f"| {st} | {what} | {detail} |")
    fixes = [(st, what, fix) for st, what, _, fix in rows if fix]
    if fixes:
        print("\n## Cómo arreglarlo\n")
        for st, what, fix in fixes:
            print(f"- **{what}** ({st}): {fix}")
    bad = any(st == FALLO for st, *_ in rows)
    print("\nResultado: " + ("hay que arreglar lo marcado como FALTA antes de analizar vídeos."
                              if bad else "todo listo para /dup-video:analisis-edicion."))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
