# Edición Alborná

Una skill en español para escribir, grabar y montar historias verticales con Claude. Parte de objetos y gestos filmables con un teléfono. Combina voces reales, pausas con intención, collage de papel y seis paletas de color para Reels, Shorts y TikTok.

> «Ma, ¿cuánta agua le pongo al arroz?»
>
> El plano se abre. La receta está delante de él y el arroz ya está servido.
>
> «¿Cómo te fue hoy, ma?»

El [guion completo](edicion-alborna/references/ejemplos.md) explica en qué momento revelar la hoja y cuánto espacio dejar a la reacción. También hay ejemplos de comedia y demostración de producto.

## Instalar

**Claude web o escritorio.** Descarga [edicion-alborna.zip](edicion-alborna.zip) con el botón de descarga de GitHub. En Claude abre Personalizar → Habilidades → + → Crear habilidad → Subir una habilidad. Carga el ZIP sin descomprimir y actívalo. El ZIP general de GitHub contiene el repositorio completo y tiene otra estructura.

**Claude Code en macOS.** Para instalar a nivel personal, con Git disponible, ejecuta en Terminal lo siguiente. Si ya existe la carpeta de destino, el comando se detendrá sin reemplazarla.

```bash
mkdir -p "$HOME/.claude/skills"
temporal="$(mktemp -d)" &&
git clone --depth 1 https://github.com/DanielAntonio8a/edicion-alborna.git "$temporal/repo" &&
mkdir "$HOME/.claude/skills/edicion-alborna" &&
cp -R "$temporal/repo/edicion-alborna/." "$HOME/.claude/skills/edicion-alborna/"
```

También puedes descomprimir el ZIP instalable y copiar la carpeta `edicion-alborna` a `~/.claude/skills/`. Para limitarla a un proyecto, cópiala a `.claude/skills/` dentro de ese proyecto. Abre Claude Code y prueba `/edicion-alborna` con una frase. Consulta las guías oficiales de [Claude](https://support.claude.com/es/articles/12512198-como-crear-habilidades-personalizadas) y [Claude Code](https://code.claude.com/docs/es/skills).

## Probar en un minuto

**Ideas**

> /edicion-alborna Dame ocho ideas grabables en una tarde con un teléfono. Mezcla calle, amigos, comida, deporte y universidad. Elige dos que funcionen incluso sin voz. Nada sobre IA.

**Guion**

> /edicion-alborna Quiero 30 segundos sobre dos amigos que ya no se escriben. Solo puedo salir yo. Empieza como comedia y termina con algo que duela un poco. Dame tres arranques, el guion limpio y las tomas en orden de rodaje.

**Edición local**

> /edicion-alborna Revisa los clips que te indico de la carpeta material. Arma un primer corte vertical. Conserva la pausa antes de la última respuesta, usa la voz original y dos rótulos como máximo. Si puedes ejecutar FFmpeg, genera una previa, comprueba el resultado y entrega el plan. No sobrescribas los originales.

Para ideas y guiones basta con la skill. Para renderizar, el entorno necesita archivos accesibles, Python 3.10+, FFmpeg con libx264 y AAC, y ffprobe. Los rótulos requieren Pillow 10+. Whisper local es opcional. El montaje automático cubre cortes, escala, narración, rótulos, recortes, oscilación, subtítulos y acentos de audio. El seguimiento de sujetos y el 3D se dirigen por separado. Los archivos de ejemplo son rutas ficticias. No se distribuyen grabaciones de terceros.

## Recursos

- [Prompt maestro para copiar sin instalar](prompt-maestro.md)
- [Análisis de Julián Estrada Alborná y fuentes con minutos](edicion-alborna/references/lectura.md)
- [Doce ideas de partida y siete formas de contarlas](edicion-alborna/references/historias.md)
- [Rodaje, paletas y diseño sonoro](edicion-alborna/references/montaje.md)
- [Comandos, configuración y límites del render](edicion-alborna/references/ejecucion.md)
- [Plan JSON editable de ejemplo](edicion-alborna/assets/plan.ejemplo.json)

## Comprobación local

```bash
python3 -B tests/prueba.py
```

La prueba usa patrones y tonos temporales generados con FFmpeg. Verifica cortes, clips mudos, dos cadencias, gráficos, una pista de voz, subtítulos, sincronización de efectos y rechazo de sobrescrituras. No necesita conexión, modelos descargados ni archivos del usuario.

Proyecto independiente de análisis y práctica audiovisual. No está afiliado a Julián Alborná, Vane Motion, Preguntas Incómodas o Anthropic. Los ejemplos y el código son originales. Los ajustes son puntos de partida, sin garantías de alcance o retención.
