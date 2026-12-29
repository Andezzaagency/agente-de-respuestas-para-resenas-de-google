# Agente de respuestas para reseñas de Google

Equipo de 7 agentes digitales de la agencia de marketing **Andezza**. Cada agente dirige su propio despacho.

| Agente | Función | Definición |
|---|---|---|
| Ximena | Copywriter | `.claude/agents/copywriter.md` |
| Samuel | Editor de vídeo | `.claude/agents/editor-video.md` |
| Cassie | Community manager | `.claude/agents/community-manager.md` |
| Julián | Respuesta a reseñas de Google | `.claude/agents/respuesta-resenas.md` |
| Pepito | Diseño gráfico | `.claude/agents/disenador-grafico.md` |
| Juancito | Experto en páginas web | `.claude/agents/experto-web.md` |
| Camaleón | Campañas de Meta Ads y Google Ads | `.claude/agents/experto-ads.md` |

`oficina/index.html` es la oficina Andezza en 3D: un departamento por agente y una sala de coworking con cafetería.

## Horario
Los agentes trabajan de lunes a viernes de 8:00 a 17:00 (hora local). Fuera de ese horario duermen.

Por ahora los agentes trabajan **por encargo** en una sesión de Claude Code. El primero en funcionar de verdad es Samuel: edita vídeos que le dejáis en Google Drive (ver `samuel/README.md`).

## Credenciales (no se guardan aquí)
Julián necesita `GBP_CLIENT_ID`, `GBP_CLIENT_SECRET` y `GBP_REFRESH_TOKEN` en la configuración del entorno. No subas nunca claves ni archivos `.env` a este repositorio.
