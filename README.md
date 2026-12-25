# Edición Alborná

**[Descargar edicion-alborna.skill](https://github.com/DanielAntonio8a/edicion-alborna/raw/refs/heads/main/edicion-alborna.skill)** · [Descargar edicion-alborna.zip](https://github.com/DanielAntonio8a/edicion-alborna/raw/refs/heads/main/edicion-alborna.zip)

Los dos archivos incluyen la misma skill. Elige uno y súbelo tal como lo descargaste.

Una skill en español para escribir, grabar y montar historias verticales con Claude. Parte de objetos y gestos filmables con un teléfono. Combina voces reales, pausas con intención, collage de papel y seis paletas de color para Reels, Shorts y TikTok.

> «Ma, ¿cuánta agua le pongo al arroz?»
>
> El plano se abre. La receta está delante de él y el arroz ya está servido.
>
> «¿Cómo te fue hoy, ma?»

El [guion completo](references/ejemplos.md) explica en qué momento revelar la hoja y cuánto espacio dejar a la reacción. También hay ejemplos de comedia y demostración de producto.

## Instalar

### Claude en tu Mac o en la web

1. Descarga **edicion-alborna.skill** con el primer enlace de esta página. Si tu versión de Claude solo admite ZIP, usa el segundo enlace.
2. En Claude abre **Plugins → Agregar → Subir un plugin**. Algunas versiones muestran **Personalizar → Habilidades → + → Subir una habilidad**.
3. Si hay un archivo anterior seleccionado, retíralo con la **×**. Selecciona la descarga nueva, verifica que aparezca **edicion-alborna** en la vista previa y pulsa **Subir**.
4. Habilita la skill y prueba uno de los ejemplos de abajo en un chat nuevo.

Si ves el aviso «Zip cannot contain nested zip files», descarta la descarga anterior del repositorio y usa el enlace directo de arriba. Evita volver a comprimir el instalador. Si Safari te descomprime el ZIP automáticamente, elige la versión .skill.

### Claude Code en macOS

Para instalarla en tus proyectos, descarga el instalador ZIP, descomprímelo y copia la carpeta **edicion-alborna** a `~/.claude/skills/`. Si solo la necesitas en un proyecto, cópiala a `.claude/skills/` dentro de él. El resultado debe tener `edicion-alborna/SKILL.md` y sus carpetas `assets`, `references` y `scripts` al mismo nivel. Abre Claude Code y prueba `/edicion-alborna`.

Si prefieres Terminal, estos comandos copian únicamente los componentes de la skill y se detienen si la carpeta de destino ya existe.

```bash
destino="$HOME/.claude/skills/edicion-alborna"
mkdir -p "$HOME/.claude/skills" &&
temporal="$(mktemp -d)" &&
git clone --depth 1 https://github.com/DanielAntonio8a/edicion-alborna.git "$temporal/repo" &&
mkdir "$destino" &&
cp -R "$temporal/repo/SKILL.md" "$temporal/repo/assets" "$temporal/repo/references" "$temporal/repo/scripts" "$destino/"
```

Consulta las guías oficiales de [Claude](https://support.claude.com/es/articles/12512180) y [Claude Code](https://code.claude.com/docs/es/skills).

## Probar en un minuto

**Ideas**

> /edicion-alborna Dame ocho ideas grabables en una tarde con un teléfono. Mezcla calle, amigos, comida, deporte y universidad. Elige dos que funcionen incluso sin voz. Nada sobre IA.

**Guion**

> /edicion-alborna Quiero 30 segundos sobre dos amigos que ya no se escriben. Solo puedo salir yo. Empieza como comedia y termina con algo que duela un poco. Dame tres arranques, el guion limpio y las tomas en orden de rodaje.

**Tendencias de videos hechos con IA**

> /edicion-alborna Vendo café y tengo tomas del molino y la finca. ¿Cómo harías un Reel que sorprenda en los primeros dos segundos?

En encargos creativos, la skill busca formatos recientes en las redes que pueda consultar, enlaza los ejemplos y te pregunta cómo adaptarlos. Si el entorno carece de acceso a redes, ofrece una idea sin afirmar que está en tendencia. Puedes elegir entre una recreación con IA y una solución de rodaje real. El render local con FFmpeg trabaja con archivos ya disponibles.

**Edición local**

> /edicion-alborna Revisa los clips que te indico de la carpeta material. Arma un primer corte vertical. Conserva la pausa antes de la última respuesta, usa la voz original y dos rótulos como máximo. Si puedes ejecutar FFmpeg, genera una previa, comprueba el resultado y entrega el plan. No sobrescribas los originales.

Para ideas y guiones basta con la skill. Para renderizar, el entorno necesita archivos accesibles, Python 3.10+, FFmpeg con libx264 y AAC, y ffprobe. Los rótulos requieren Pillow 10+. Whisper local es opcional. El montaje automático cubre cortes, escala, narración, rótulos, recortes, oscilación, subtítulos y acentos de audio. El seguimiento de sujetos y el 3D se dirigen por separado. Los archivos de ejemplo son rutas ficticias. No se distribuyen grabaciones de terceros.

## Recursos

- [Prompt maestro para copiar sin instalar](prompt-maestro.md)
- [Análisis de Julián Estrada Alborná y fuentes con minutos](references/lectura.md)
- [Doce ideas de partida y siete formas de contarlas](references/historias.md)
- [Búsqueda de tendencias de videos hechos con IA y propuestas para el creador](references/tendencias-ia.md)
- [Rodaje, paletas y diseño sonoro](references/montaje.md)
- [Comandos, configuración y límites del render](references/ejecucion.md)
- [Plan JSON editable de ejemplo](assets/plan.ejemplo.json)

## Comprobación local

```bash
python3 -B tests/paquete.py
python3 -B tests/prueba.py
```

El primer comando comprueba el contenido de los instaladores y del ZIP que produce Git para la rama principal. Al modificar la skill, regenera los instaladores con `python3 -B tests/paquete.py --generar --arbol "$(git write-tree)"` después de preparar los cambios de código con Git.

La segunda prueba usa patrones y tonos temporales generados con FFmpeg. Verifica cortes, clips mudos, dos cadencias, gráficos, una pista de voz, subtítulos, sincronización de efectos y rechazo de sobrescrituras. No necesita conexión, modelos descargados ni archivos del usuario.

Proyecto independiente de análisis y práctica audiovisual. No está afiliado a Julián Alborná, Vane Motion, Preguntas Incómodas o Anthropic. Los ejemplos y el código son originales. Los ajustes son puntos de partida, sin garantías de alcance o retención.
