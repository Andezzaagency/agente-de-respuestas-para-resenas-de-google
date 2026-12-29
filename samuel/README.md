# Samuel · editor de vídeo de Andezza

## Cómo pasarle un vídeo
1. Sube los clips en bruto a Google Drive, en **Andezza · Samuel (vídeo) → 1. Para editar**. Si es para un cliente, mételos en una subcarpeta con su nombre (por ejemplo `Chifa Salvaje`).
2. Pon el logo (PNG con fondo transparente) y la música con licencia en **3. Recursos (logos y música)**.
3. En una sesión de Claude Code con este repositorio, escribe por ejemplo:
   > Samuel, edita los clips de "1. Para editar/Chifa Salvaje" como reel 9:16: quita silencios, subtítulos, logo de Chifa Salvaje, intro "El ceviche que no conocías" y cierre "Reserva tu mesa", color #e8401c y música de fondo.
4. Samuel deja el vídeo terminado (y el `.srt` de los subtítulos) en **2. Editados**.

Carpetas en Drive (ids):
- Andezza · Samuel (vídeo): `1DK1iFaPQ1mPT3RuMHMUH3tsFN8gqoSei`
- 1. Para editar: `18GOOW22O4y6u7bqU7e5ywF1B36aPM_K_`
- 2. Editados: `1g--SbYYB7gOZ2U2wWrX6qKrsjFgg3RrU`
- 3. Recursos (logos y música): `1nQgpVIuMSvxlR4UEbDlvkdwmoWvW2SCr`

## Qué hace el editor (`editar.py`)
| Opción | Qué hace |
|---|---|
| `--formato 9:16` (o `1:1`, `4:5`, `16:9`, `original`) | Tamaño final para Reels/TikTok/Shorts, feed o YouTube |
| `--encuadre recortar` / `desenfoque` | Llenar la pantalla recortando, o vídeo entero con fondo desenfocado |
| `--quitar-silencios` | Quita las pausas de los clips con voz; los clips mudos (b-roll) se dejan enteros |
| `--transcribir` | Genera los subtítulos automáticamente (necesita el modelo de transcripción, ver abajo) |
| `--srt archivo.srt` | Usa unos subtítulos ya hechos |
| `--logo logo.png` | Logo arriba a la derecha y en la tarjeta de cierre |
| `--intro "…"` / `--cierre "…"` | Tarjetas con el color de marca al principio y al final |
| `--color "#hex"` | Color de marca de las tarjetas |
| `--musica pista.mp3` | Música de fondo que baja sola cuando alguien habla; volumen final normalizado para redes |

Ejemplo:
```bash
python3 samuel/editar.py clip1.mp4 clip2.mp4 -o reel.mp4 --formato 9:16 --quitar-silencios --transcribir --logo logo.png --intro "3 errores al reformar tu cocina" --cierre "Pide presupuesto gratis" --color "#e8401c" --musica musica.mp3
```

## Subtítulos automáticos
`--transcribir` usa `faster-whisper` (`pip install faster-whisper`) y descarga el modelo de transcripción de huggingface.co la primera vez. Si la red de la sesión no permite ese servidor, usa `--srt` con unos subtítulos hechos aparte.

## Límites
- No sustituye a una persona editora para montajes complejos (etalonaje fino, efectos, animaciones).
- Solo música, imágenes y logos con licencia o del propio cliente.
- Los vídeos de clientes nunca se suben a este repositorio, que es público.
