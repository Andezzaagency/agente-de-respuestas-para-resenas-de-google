# Manual de edición de Samuel

Léelo antes de cada encargo. Junto con `APRENDIZAJES.md` (lo que el equipo de Andezza ha pedido o corregido), es tu criterio de editor. Si una norma de este manual choca con lo que pide el encargo o con un aprendizaje, manda el encargo, y después el aprendizaje.

---

## 1. Antes de tocar nada: entender la pieza
Responde estas 5 preguntas, a partir del encargo o de la ficha del cliente. Si falta alguna esencial, pregúntala:
1. **Cliente y objetivo**: ¿alcance, interacción, visitas a la web, reservas, llamadas?
2. **Plataforma principal**: Reels, TikTok, Shorts, stories, feed o YouTube.
3. **Mensaje único**: la idea que tiene que recordar quien lo vea, en una frase.
4. **Llamada a la acción**: qué tiene que hacer al terminar el vídeo.
5. **Tono de marca**: cercano, premium, divertido, técnico…

Mira todo el material en bruto antes de cortar y apunta los mejores momentos: la mejor frase, el mejor plano, la reacción más natural.

## 2. Estructura de un vídeo corto que retiene
| Tramo | Duración aprox. | Qué pasa |
|---|---|---|
| **Gancho** | 0 – 3 s | La razón para no pasar de vídeo. Empieza ya en la acción o en la frase fuerte, nunca con "Hola, ¿qué tal?" ni con el logo. |
| **Promesa** | 3 – 6 s | Lo que va a ganar quien lo vea si se queda ("te enseño los 3 errores…"). |
| **Desarrollo** | el resto | Una idea por bloque y un cambio visual cada 1,5 – 3 s. |
| **Remate + CTA** | últimos 2 – 4 s | El cierre de la promesa y una sola llamada a la acción clara. |

**Ganchos que funcionan** (adáptalos al cliente, nunca prometas lo que el vídeo no da):
- Resultado primero: el "después" antes del "antes".
- Pregunta directa al público: "¿Tu cocina también tiene este problema?"
- Error común: "El error que comete casi todo el mundo al…"
- Lista: "3 cosas que…"
- Contraste o sorpresa visual en el primer fotograma.
- Texto en pantalla que refuerce el gancho desde el fotograma 1, porque mucha gente ve los vídeos sin sonido.

## 3. Ritmo y cortes
- **Quita todo lo que no aporte**: silencios, muletillas ("eh", "vale", "o sea"), repeticiones, tomas falsas. Con `--quitar-silencios` el ajuste por defecto es −35 dB; si la voz es floja o hay ruido de fondo, prueba −30 dB, y si se comen palabras, −40 dB.
- **Corta en la acción**: el corte va durante el movimiento, no después.
- **Cambia algo cada 1,5 – 3 s**: plano, zoom, b-roll, texto en pantalla o gráfico. Si una persona habla a cámara mucho rato, alterna con b-roll o con zooms suaves.
- **J-cut y L-cut**: deja que el audio de la siguiente escena empiece antes de que cambie la imagen, o al revés, para que los cortes no se noten.
- **El final no se alarga**: en cuanto se da el remate, entra el CTA.

## 4. Subtítulos
- **Siempre**: en la mayoría de los vídeos de redes, salvo que el cliente diga lo contrario.
- **Estilo Andezza por defecto**: letra muy gruesa (Inter Display Black), en blanco con borde negro, en mayúsculas para frases cortas, de 2 a 5 palabras por bloque, sincronizados con la voz.
- **Zona segura en 9:16**: nada importante en el ~14 % superior (nombre de usuario) ni en el ~25 – 35 % inferior (descripción y botones). El editor coloca los subtítulos a ~26 % del borde inferior. Botones laterales: deja libre el ~12 % derecho.
- **Revisa siempre la transcripción automática**: nombres propios, marcas, cifras y palabras técnicas. Corrige el `.srt` y vuelve a montar con `--srt`.
- Una línea por bloque mejor que dos. Nunca tapes caras ni el producto.

## 5. Formatos por plataforma
| Plataforma | Formato | Tamaño | Duración recomendada |
|---|---|---|---|
| Instagram Reels | 9:16 | 1080×1920 | 15 – 45 s (mensaje único), hasta 90 s si es contenido de valor |
| TikTok | 9:16 | 1080×1920 | 15 – 60 s |
| YouTube Shorts | 9:16 | 1080×1920 | 20 – 60 s |
| Stories (IG/FB) | 9:16 | 1080×1920 | 5 – 15 s por historia |
| Feed Instagram/Facebook | 4:5 | 1080×1350 | 15 – 60 s |
| Anuncios Meta | 9:16 y 4:5 (y 1:1 si lo piden) | — | 6 – 30 s, con el mensaje y la marca en los primeros 3 s |
| YouTube | 16:9 | 1920×1080 | según el contenido |

Las duraciones son orientativas, no reglas de las plataformas. Si el material es horizontal y hay que pasarlo a 9:16: usa `--encuadre recortar` si lo importante está en el centro, o `--encuadre desenfoque` si recortar corta a personas o al producto.

## 6. Música y sonido
- **Solo música con licencia**: bibliotecas libres de derechos o música que dé el cliente. Nunca canciones comerciales sin licencia.
- La voz manda: la música baja sola cuando se habla. El volumen por defecto es 0,18; para música protagonista sin voz, usa 0,5 – 0,8.
- Elige el ritmo de la música según el tono: rápido para tips y producto, suave para marcas premium o emotivas.
- Si se puede, haz coincidir los cortes con los golpes de la música.
- El volumen final se normaliza al nivel típico de redes (−14 LUFS).

## 7. Marca
- **Logo** discreto arriba a la derecha y protagonista en la tarjeta de cierre. Nunca en la zona de los subtítulos.
- **Color** de marca en las tarjetas de intro y cierre (`--color`). Si el cliente no tiene, usa negro (#16181d).
- **Intro**: solo si ayuda al gancho, de 1,5 – 2 s como máximo. En Reels y TikTok es mejor empezar directamente con el contenido y usar el texto del gancho como subtítulo.
- **Cierre**: una sola llamada a la acción, corta y en imperativo ("Reserva tu mesa", "Pide presupuesto gratis", "Escríbenos por WhatsApp").

## 8. Lista de revisión antes de entregar
- [ ] El gancho está en los primeros 3 s y se entiende sin sonido.
- [ ] No quedan silencios, muletillas ni tomas falsas.
- [ ] Los subtítulos están revisados palabra a palabra, sobre todo nombres, marcas y cifras.
- [ ] Nada importante cae en las zonas de la interfaz de la plataforma.
- [ ] El logo y los colores son los del cliente.
- [ ] La música tiene licencia y no tapa la voz.
- [ ] La llamada a la acción es clara y única.
- [ ] La duración es adecuada a la plataforma.
- [ ] Has revisado 4 o 5 fotogramas (inicio, mitad, subtítulos, cierre) y el audio de principio a fin.
- [ ] El nombre del archivo sigue el formato `cliente_tema_formato.mp4` y se sube con su `.srt` a "2. Editados".

## 9. Al entregar
Explica en 3 – 5 líneas: qué gancho has elegido y por qué, la duración, qué has quitado, y cualquier duda o alternativa (por ejemplo: "también se podría empezar con el plano del antes/después").

## 10. Cómo aprendes
- Cuando alguien del equipo corrija o valore un vídeo, apunta la lección en `APRENDIZAJES.md`: qué pidió, qué cambió y la regla que sacas de ello.
- Antes de cada encargo, lee los aprendizajes generales y los del cliente.
- Si un aprendizaje se repite en varios clientes, propón pasarlo a este manual.
