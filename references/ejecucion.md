# Edición en Claude Code o en un entorno con archivos

## Dónde puede trabajar

En Claude web utiliza el guion, la dirección y la tabla de montaje sin dependencias. Para editar de verdad, primero confirma que el entorno puede leer los archivos locales entregados y ejecutar los comandos. Si carece de ellos, ofrece un plan y las instrucciones para la Mac. No simules que puedes abrir el disco del usuario. En Claude Code local, usa las herramientas disponibles dentro del proyecto. Nunca publiques videos o planes por el hecho de editar.

## Requisitos y diagnóstico

Necesitas Python 3.10+, FFmpeg con libx264 y AAC y ffprobe. Los gráficos y subtítulos incrustados requieren Pillow 10 o posterior. Whisper es opcional. Los comandos presuponen una terminal en el proyecto de video. Ajusta `SK` si el usuario tiene la skill instalada en otro lugar. Usa la carpeta real que contiene SKILL.md.

```bash
SK="$HOME/.claude/skills/edicion-alborna"
test -f "$SK/scripts/montar.py"
python3 --version
ffmpeg -version
ffprobe -version
python3 -c "import PIL; print(PIL.__version__)"
```

En macOS con Homebrew y sin FFmpeg, `brew install ffmpeg`. Para aislar Python, desde el directorio del proyecto ejecuta `python3 -m venv .venv`, `source .venv/bin/activate` y `python3 -m pip install 'Pillow>=10'`. La instalación es independiente de cargar la skill. No alteres una instalación global ni descargues modelos sin que la persona lo solicite.

## Preparar una toma

```bash
python3 "$SK/scripts/analizar.py" "material/toma 1.mov" trabajo-01 --revisar
```

Usa una carpeta nueva. Con `--revisar` el plan conserva todo y `pausas.json` enumera silencios candidatos. Sin esa opción genera un primer corte editable. El umbral inicial es −35 dB durante más de 0,25 s y el margen es 0,08 s por extremo. Ajusta `--db -40 --umbral 0.32 --margen 0.09` si se pierden sílabas suaves. El detector de nivel no distingue intención. No recortes automáticamente entrevistas con música, ambientes ruidosos o silencios expresivos. Si no hay audio se conserva el plano entero.

Para transcripción opcional instala `openai-whisper` en el entorno virtual con permiso y pasa un modelo oficial .pt de confianza ya disponible, por ejemplo `--modelo "$HOME/.cache/whisper/small.pt"`. No abras pesos desconocidos. El procesamiento de voz es local en CPU y puede tardar. Se guardan palabras con tiempos de origen y posibles muletillas en `transcripcion.json`. Valida nombres, negaciones y frases. No se borran palabras automáticamente ni se generan subtítulos fiables sin revisar.

## Escribir el plan

Copia el ejemplo a la carpeta de trabajo o modifica una copia del plan generado. Sustituye todas las rutas de ejemplo. Los archivos se resuelven desde la carpeta del JSON. Usa solo medios locales de confianza. Los marcadores son segundos decimales y el final de cada intervalo se excluye.

| Campo | Interpretación |
|---|---|
| `fps` y `grafica_fps` | Salida 24, 25, 30, 50 o 60. Gráficos 12 o 15. Elige 24/12 o 30/15 cuando encajen con la fuente |
| `paleta` y `fuente` | Uno de los seis nombres de la guía o lista con tres códigos hexadecimales de tinta, papel y acento. `fuente` es una ruta TTF/OTF opcional |
| `clips` | Lista ordenada de archivos de video con `archivo`, `entrada` y `salida` en tiempo de **origen**. Para cambiar de escala parte una toma en dos |
| `ajuste`, `zoom`, `centro_x`, `centro_y` | `encajar` conserva la imagen con bandas si hace falta. `llenar` recorta. Zoom 1.0–1.5, recomendado hasta 1.15. El centro va de 0 a 1 sobre el excedente recortable, por defecto 0.5 |
| `mudo` | `true` silencia el plano. El audio de cada clip acompaña sus cortes. Usa esta opción si sustituyes el audio por una narración completa |
| `narracion` | Objeto opcional con `archivo` de voz real, `entrada` en el audio original, `inicio` en la salida y `ganancia_db`. Por defecto los tres valores son 0. La voz continúa por encima de los cambios de plano y termina como máximo al final del montaje. Silencia los clips que dupliquen la voz |
| `rotulos` | Cada objeto requiere `inicio` y `fin` en tiempo de **montaje** y solo un `texto` o una `imagen` local. El PNG con transparencia conserva la silueta. Admite WebP o JPEG estático. El texto usa mayúsculas |
| Posición y aspecto | `x` e `y` son el centro como fracción del lienzo. `papel: true` cambia el relleno. `balanceo: false` fija la capa. `ancho` de imagen va de 0.1 a 0.72, sin agrandar el original |
| `subtitulos` | Lista cronológica sin solapes con `inicio`, `fin` y `texto` sobre el montaje. Usa `\n` para dos líneas. Escribe SRT si hay entradas. `--incrustar` lo dibuja también en el MP4 |
| `sonidos` | Lista opcional de efectos y música locales con `archivo` e `inicio` en el montaje. Admite `duracion` en segundos y `ganancia_db` entre −80 y 0 dB (por defecto −18 dB). No se descargan sonidos |

Verifica la [procedencia de cada audio](montaje.md) antes de incluirlo. Por ejemplo, `{"archivo":"base.wav","inicio":1,"duracion":3,"ganancia_db":-26}` reproduce los primeros tres segundos de la base del segundo 1 al 4 del montaje. El script aplica una ganancia fija por entrada. Si necesitas fundidos o bajar la música solo durante una frase, prepara una copia con esos cambios antes de mezclar.

**Recalcular tiempos después de cada corte.** Para una palabra dentro de una toma conservada, suma las duraciones de las tomas anteriores redondeadas al cuadro más cercano y añade el tiempo de origen menos la entrada de la toma. Si conservas 0–2 y 4–7, una palabra en 4,5 pasa a 2,5. Una palabra cortada se descarta o se restaura su toma. Si una frase atraviesa dos tomas, divídela y repásala. El render aproxima tiempos al cuadro de salida. Verifica A/V si la fuente tiene arranques desfasados, velocidad variable, HDR o pistas múltiples. Selecciona la primera pista de cada tipo.

## Render y verificación

```bash
python3 "$SK/scripts/montar.py" trabajo-01/plan.json trabajo-01/prueba.mp4 --validar --incrustar
python3 "$SK/scripts/montar.py" trabajo-01/plan.json trabajo-01/prueba.mp4 --previa --incrustar
python3 "$SK/scripts/montar.py" trabajo-01/plan.json trabajo-01/final.mp4 --incrustar
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,duration -of json trabajo-01/final.mp4
```

`--validar` arma el plan y las capas sin codificar. La previa renderiza 540 × 960. El máster renderiza 1080 × 1920. Comprueba la previa antes de generar el máster. Si falta una fuente o una línea se desborda, acórtala o divídela. Si se solapan rótulos y subtítulos, muévelos. Usa nombres distintos para nuevas versiones. Conserva plan, subtítulos y notas junto al resultado privado. Los scripts rechazan sobrescribir la salida. Un plan puede revelar rutas locales y una transcripción puede contener datos personales.

El flujo está pensado para piezas breves SDR con audio sincronizado. No detecta rostros, no transcribe si falta el modelo, no reconstruye escenas ni garantiza la sonoridad final. Los programas aceptan un plan local preparado por el editor. Antes de ejecutar uno ajeno revisa todas sus rutas y campos. Consulta [FFmpeg](https://www.ffmpeg.org/ffmpeg-filters.html) y [Whisper](https://github.com/openai/whisper) si cambia el entorno.
