#!/usr/bin/env python3
"""Editor de vídeo de Samuel (agencia Andezza).

Convierte uno o varios clips en bruto en un vídeo listo para redes:
formato 9:16 / 1:1 / 16:9, quita silencios, subtítulos grabados, logo,
tarjeta de intro y de cierre, y música de fondo que baja cuando se habla.

Ejemplo:
  python3 samuel/editar.py clip1.mp4 clip2.mp4 -o reel.mp4 --formato 9:16 \
      --quitar-silencios --transcribir --logo logo.png \
      --intro "3 errores al reformar tu cocina" --cierre "Pide presupuesto gratis" \
      --color "#e8401c" --musica musica.mp3
"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile, textwrap

FORMATOS = {"9:16": (1080, 1920), "1:1": (1080, 1080), "4:5": (1080, 1350), "16:9": (1920, 1080)}
FPS = 30


def run(cmd, quiet=True):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit("Error de ffmpeg:\n" + " ".join(cmd) + "\n" + r.stderr[-3000:])
    return r


def ffmpeg(*args):
    return run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args])


def probe(path):
    r = run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", path])
    d = json.loads(r.stdout)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
    a = any(s["codec_type"] == "audio" for s in d["streams"])
    if not v:
        sys.exit(f"{path} no tiene pista de vídeo.")
    w, h = int(v["width"]), int(v["height"])
    rot = 0
    for sd in v.get("side_data_list", []):
        rot = int(sd.get("rotation", 0) or 0)
    if abs(rot) in (90, 270):
        w, h = h, w
    return {"w": w, "h": h, "audio": a, "dur": float(d["format"].get("duration", 0))}


def fuente(peso="Black"):
    for q in (f"Inter Display:style={peso}", "Inter Display:style=ExtraBold", "Inter:style=Bold", "DejaVu Sans:style=Bold"):
        r = subprocess.run(["fc-match", "-f", "%{file}", q], capture_output=True, text=True)
        if r.returncode == 0 and os.path.exists(r.stdout):
            return r.stdout
    return ""


ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS),
       "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "2"]


def normalizar(src, dst, W, H, encuadre):
    """Lleva un clip al tamaño final, 30 fps, con audio estéreo (silencio si no tenía)."""
    info = probe(src)
    if encuadre == "desenfoque":
        vf = (f"[0:v]split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:5,eq=brightness=-0.06[fondo];"
              f"[b]scale={W}:{H}:force_original_aspect_ratio=decrease[fr];[fondo][fr]overlay=(W-w)/2:(H-h)/2,setsar=1,fps={FPS}[v]")
    else:
        vf = f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps={FPS}[v]"
    args = ["-i", src]
    if not info["audio"]:
        args += ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]
    amap = "0:a:0" if info["audio"] else "1:a"
    ffmpeg(*args, "-filter_complex", vf, "-map", "[v]", "-map", amap, "-shortest", *ENC, dst)


def unir(clips, dst):
    n = len(clips)
    if n == 1:
        shutil.copy(clips[0], dst)
        return
    ins = sum((["-i", c] for c in clips), [])
    fc = "".join(f"[{i}:v][{i}:a]" for i in range(n)) + f"concat=n={n}:v=1:a=1[v][a]"
    ffmpeg(*ins, "-filter_complex", fc, "-map", "[v]", "-map", "[a]", *ENC, dst)


def quitar_silencios(src, dst, umbral_db=-35, minimo=0.6, margen=0.15):
    dur = probe(src)["dur"]
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", src, "-af", f"silencedetect=noise={umbral_db}dB:d={minimo}", "-f", "null", "-"],
                       capture_output=True, text=True)
    ini = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", r.stderr)]
    fin = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", r.stderr)]
    if len(fin) < len(ini):
        fin.append(dur)
    keep, t = [], 0.0
    for s, e in zip(ini, fin):
        a, b = t, min(dur, s + margen)
        if b - a > 0.05:
            keep.append((a, b))
        t = max(0.0, e - margen)
    if dur - t > 0.05:
        keep.append((t, dur))
    quitado = dur - sum(b - a for a, b in keep)
    if not keep or quitado < 0.3:
        shutil.copy(src, dst)
        return 0.0
    expr = "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in keep)
    ffmpeg("-i", src, "-vf", f"select='{expr}',setpts=N/FRAME_RATE/TB",
           "-af", f"aselect='{expr}',asetpts=N/SR/TB", *ENC, dst)
    return quitado


def transcribir(src, srt, idioma, modelo):
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("Para --transcribir hace falta: pip install faster-whisper")
    try:
        m = WhisperModel(modelo, device="cpu", compute_type="int8")
    except Exception as e:
        sys.exit("No se pudo cargar el modelo de transcripción (¿la red permite huggingface.co?): " + str(e)[:300])
    segs, _ = m.transcribe(src, language=idioma, word_timestamps=True, vad_filter=True)
    palabras = [w for s in segs for w in (s.words or [])]
    bloques, cur = [], []
    for w in palabras:
        txt = " ".join(x.word.strip() for x in cur + [w])
        if cur and (len(txt) > 22 or w.start - cur[-1].end > 0.6 or cur[-1].word.strip()[-1:] in ".?!,"):
            bloques.append(cur)
            cur = []
        cur.append(w)
    if cur:
        bloques.append(cur)
    escribir_srt([(b[0].start, b[-1].end, " ".join(x.word.strip() for x in b)) for b in bloques], srt)
    return len(bloques)


def tc(t):
    ms = int(round(t * 1000))
    return f"{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}"


def escribir_srt(items, path):
    with open(path, "w", encoding="utf-8") as f:
        for i, (a, b, txt) in enumerate(items, 1):
            f.write(f"{i}\n{tc(a)} --> {tc(b)}\n{txt}\n\n")


def ass_color(hexcol):
    h = hexcol.lstrip("#")
    return f"&H00{h[4:6]}{h[2:4]}{h[0:2]}".upper()


def leer_srt(path):
    txt = open(path, encoding="utf-8-sig").read().replace("\r", "")
    items = []
    for b in re.split(r"\n\s*\n", txt.strip()):
        m = re.search(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)\s*\n(.*)", b, re.S)
        if m:
            g = [int(x) for x in m.groups()[:8]]
            a = g[0]*3600 + g[1]*60 + g[2] + g[3]/1000
            e = g[4]*3600 + g[5]*60 + g[6] + g[7]/1000
            items.append((a, e, " ".join(m.group(9).split())))
    return items


def subtitular(src, srt, dst, W, H, color):
    """Graba los subtítulos con estilo de redes: letra gruesa blanca, borde negro, en la zona segura."""
    vertical = H > W
    tam = round(H * (0.036 if vertical else 0.055))
    margen = round(H * (0.26 if vertical else 0.08))
    t = lambda x: f"{int(x//3600)}:{int(x//60%60):02}:{x%60:05.2f}"
    lineas = [
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 0", "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
        "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        f"Style: Redes,Inter Display Black,{tam},&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,"
        f"{max(4, tam//9)},2,2,{W//10},{W//10},{margen},1", "",
        "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    for a, e, txt in leer_srt(srt):
        txt = txt.replace("{", "(").replace("}", ")")
        lineas.append(f"Dialogue: 0,{t(a)},{t(e)},Redes,,0,0,0,,{txt.upper() if len(txt) < 40 else txt}")
    ass = dst + ".ass"
    with open(ass, "w", encoding="utf-8") as f:
        f.write("\n".join(lineas) + "\n")
    s = ass.replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
    ffmpeg("-i", src, "-vf", f"ass='{s}'", "-c:a", "copy",
           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", dst)


def poner_logo(src, logo, dst, W, H):
    lw = round(W * 0.16)
    m = round(W * 0.05)
    ffmpeg("-i", src, "-i", logo, "-filter_complex",
           f"[1:v]scale={lw}:-1,format=rgba,colorchannelmixer=aa=0.92[l];[0:v][l]overlay=W-w-{m}:{m}[v]",
           "-map", "[v]", "-map", "0:a", "-c:a", "copy", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
           "-pix_fmt", "yuv420p", dst)


def tarjeta(texto, dst, W, H, color, dur, logo=None):
    """Clip de color de la marca con texto centrado (intro o cierre)."""
    ancho = 16 if H > W else 26
    lineas = textwrap.wrap(texto, ancho)[:5]
    tam = round(W * (0.085 if H > W else 0.06))
    f = fuente("Black")
    ff = f"fontfile='{f}':" if f else ""
    alto = round(tam * 1.25)
    y0 = f"(h-{alto * len(lineas)})/2"
    partes = []
    for i, l in enumerate(lineas):
        tf = f"{dst}.{i}.txt"
        with open(tf, "w", encoding="utf-8") as fh:
            fh.write(l)
        partes.append(f"drawtext={ff}textfile='{tf}':fontcolor=white:fontsize={tam}:"
                      f"x=(w-text_w)/2:y={y0}+{i * alto}:alpha='min(1,t/0.35)'")
    dt = ",".join(partes)
    args = ["-f", "lavfi", "-i", f"color=c={color}:s={W}x{H}:r={FPS}:d={dur}",
            "-f", "lavfi", "-i", f"anullsrc=r=48000:cl=stereo"]
    fc = f"[0:v]{dt}[t]"
    if logo:
        lw = round(W * 0.3)
        args += ["-i", logo]
        fc += f";[2:v]scale={lw}:-1[l];[t][l]overlay=(W-w)/2:H*0.78-h/2[v]"
    else:
        fc += ";[t]null[v]"
    ffmpeg(*args, "-filter_complex", fc, "-map", "[v]", "-map", "1:a", "-t", str(dur), *ENC, dst)


def musica_fondo(src, musica, dst, volumen):
    dur = probe(src)["dur"]
    fc = (f"[1:a]volume={volumen},afade=t=in:d=1,afade=t=out:st={max(0, dur-1.5):.2f}:d=1.5,atrim=0:{dur:.2f}[m];"
          f"[0:a]asplit[voz][clave];[m][clave]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[md];"
          f"[voz][md]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    ffmpeg("-i", src, "-stream_loop", "-1", "-i", musica, "-filter_complex", fc, "-map", "0:v", "-map", "[a]",
           "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", dst)


def solo_loudnorm(src, dst):
    ffmpeg("-i", src, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", dst)


def main():
    p = argparse.ArgumentParser(description="Editor de vídeo de Samuel (Andezza)")
    p.add_argument("entradas", nargs="+", help="Clips en bruto, en el orden del montaje")
    p.add_argument("-o", "--salida", required=True)
    p.add_argument("--formato", choices=list(FORMATOS) + ["original"], default="9:16")
    p.add_argument("--encuadre", choices=["recortar", "desenfoque"], default="recortar",
                   help="recortar: llena la pantalla; desenfoque: vídeo entero con fondo desenfocado")
    p.add_argument("--quitar-silencios", action="store_true")
    p.add_argument("--umbral-silencio", type=float, default=-35, help="dB; más alto quita más")
    p.add_argument("--srt", help="Subtítulos ya hechos (.srt) para grabar en el vídeo")
    p.add_argument("--transcribir", action="store_true", help="Genera los subtítulos automáticamente")
    p.add_argument("--idioma", default="es")
    p.add_argument("--modelo", default="small")
    p.add_argument("--logo", help="PNG del logo del cliente (mejor con fondo transparente)")
    p.add_argument("--intro", help="Texto de la tarjeta inicial")
    p.add_argument("--cierre", help="Texto de la tarjeta final (llamada a la acción)")
    p.add_argument("--color", default="#16181d", help="Color de marca para las tarjetas")
    p.add_argument("--musica", help="Música de fondo con licencia (mp3/wav)")
    p.add_argument("--volumen-musica", type=float, default=0.18)
    a = p.parse_args()

    for f in a.entradas + [x for x in (a.logo, a.musica, a.srt) if x]:
        if not os.path.exists(f):
            sys.exit(f"No encuentro el archivo: {f}")
    if a.formato == "original":
        i = probe(a.entradas[0]); W, H = i["w"] - i["w"] % 2, i["h"] - i["h"] % 2
    else:
        W, H = FORMATOS[a.formato]

    tmp = tempfile.mkdtemp(prefix="samuel-")
    paso = lambda n: os.path.join(tmp, n)
    print(f"Formato {W}x{H}. Preparando {len(a.entradas)} clip(s)…")
    clips, quitado = [], 0.0
    for i, e in enumerate(a.entradas):
        c = paso(f"clip{i}.mp4"); normalizar(e, c, W, H, a.encuadre)
        if a.quitar_silencios and probe(e)["audio"]:
            c2 = paso(f"clip{i}_ss.mp4"); quitado += quitar_silencios(c, c2, a.umbral_silencio); c = c2
        clips.append(c)
    if a.quitar_silencios:
        print(f"Silencios quitados: {quitado:.1f} s (los clips sin audio se dejan enteros)")
    actual = paso("montaje.mp4"); unir(clips, actual)

    srt = a.srt
    if a.transcribir:
        srt = os.path.splitext(a.salida)[0] + ".srt"
        n = transcribir(actual, srt, a.idioma, a.modelo)
        print(f"Subtítulos generados: {n} bloques → {srt}")
    if srt:
        sig = paso("subs.mp4"); subtitular(actual, srt, sig, W, H, a.color); actual = sig
    if a.logo:
        sig = paso("logo.mp4"); poner_logo(actual, a.logo, sig, W, H); actual = sig

    piezas = []
    if a.intro:
        t = paso("intro.mp4"); tarjeta(a.intro, t, W, H, a.color, 1.8); piezas.append(t)
    piezas.append(actual)
    if a.cierre:
        t = paso("cierre.mp4"); tarjeta(a.cierre, t, W, H, a.color, 2.8, a.logo); piezas.append(t)
    if len(piezas) > 1:
        sig = paso("con_tarjetas.mp4"); unir(piezas, sig); actual = sig

    final = paso("final.mp4")
    if a.musica:
        musica_fondo(actual, a.musica, final, a.volumen_musica)
    else:
        solo_loudnorm(actual, final)
    ffmpeg("-i", final, "-c", "copy", "-movflags", "+faststart", a.salida)
    i = probe(a.salida)
    print(f"Listo: {a.salida} · {i['w']}x{i['h']} · {i['dur']:.1f} s · {os.path.getsize(a.salida)/1e6:.1f} MB")
    shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
