# Rodaje real, color y montaje

## Encuadre y dirección

Graba en vertical con luz lateral de una ventana, lente limpia y exposición estable. Pide una toma espontánea, otra con la frase más corta y una sin diálogo para reacciones. Registra diez segundos de ambiente y sonidos cercanos del objeto. Anota qué toma tiene la mejor intención. Evita corregir una mala actuación con cinco zooms.

Prioriza rostro, manos, un objeto con función dramática y una prueba real. Compón pensando en 1080 × 1920. Como punto de partida reserva para información esencial la franja horizontal de 8 % a 86 % y la vertical de 12 % a 78 %. Verifica con la interfaz de destino. Si vas a poner una palabra detrás de una persona, deja aire en el encuadre y filma un fondo limpio.

## Escoger color con intención

Toma el acento de algo que exista físicamente en la escena. Una base, un papel y un acento bastan por pieza. Mantén la piel natural y evita teñir todos los planos del color de la marca. Cambia de paleta cuando cambia el universo de la historia. Un acento excepcional dentro del mismo video puede señalar una contradicción.

| Paleta | Tinta | Papel | Acento | Objeto o escena de partida |
|---|---|---|---|---|
| tinta | #192037 | #FFF4DA | #FFBA35 | Ticket, libreta, misterio cotidiano |
| mercado | #113D36 | #FFF4DB | #A4EB94 | Cartel pintado, humor callejero |
| noche | #201735 | #F9F0FF | #C3A2FF | Mensaje de madrugada, música |
| cancha | #122045 | #E3F1FC | #69D7F8 | Cronómetro, deporte, demostración |
| casa | #481D25 | #FFF4DF | #FF9F80 | Receta, mantel, intimidad |
| archivo | #242528 | #FFFAEB | #DCCD99 | Foto impresa, recuerdo, mini documental |

Para una serie conserva un rasgo reconocible, por ejemplo el borde del papel o la tipografía. Alterna escena limpia, subrayado sobre imagen real y collage a pantalla completa según lo que la voz necesita. Evita aplicar la misma plantilla y cambiar únicamente el color.

## Montaje por pasadas

1. **Voz.** Escucha o transcribe. Marca pausas superiores a 0,25 s como candidatas. Acorta tiempos muertos manteniendo unos 80 ms de aire por extremo. Conserva una duda, una mirada o una pausa si al quitarla cambia la intención. No suprimas una muletilla que en realidad es una palabra con significado.
2. **Cortes.** Asigna a cada plano un verbo. Cortar, enfrentar, ocultar, revelar o comprobar. Prueba 100 %, 108–112 % y hasta 115 % para una palabra o reacción decisiva. Regresa al plano abierto para aportar contexto. Reencuadra con cuidado si el original es horizontal. Si el acercamiento pierde nitidez, elige un detalle grabado aparte.
3. **Collage.** Prepara siluetas reales en PNG con transparencia. Prueba borde marfil irregular de 6–14 px y sombra desplazada 8–16 px a 1080 de ancho. Usa trama de puntos y grano muy suave en papel y fondos. Evita contaminar piel, subtítulos o letra pequeña. Revisa la compresión móvil.
4. **Tiempo.** En un proyecto de 24 fps, prueba 12 fps para objetos. En 30, prueba 15. El metraje conserva su movimiento normal. Salida a 30 con gráfico a 12 alterna exposiciones de 2 y 3 cuadros. Si molesta, usa múltiplos enteros. Una oscilación de pocos píxeles sirve para un recorte vivo. Fija toda prueba que deba leerse.
5. **Tipografía.** Usa Montserrat Black, Inter ExtraBold o una sans gruesa disponible. Reserva 2–3 palabras para énfasis. Los subtítulos literales pueden ser más largos. Rompe por sentido en una o dos líneas, revisa tildes, nombres, puntuación y lectura real. Evita la duplicación idéntica de voz, rótulo y subtítulo. No reveles la respuesta mediante un subtítulo anticipado.
6. **Sonido.** Parte de diálogo claro, luego ambiente y al final música y acentos. Vincula el ataque de cada sonido al primer cuadro del cambio. Recorta el silencio inicial del efecto antes de alinearlo. Papel para una hoja, clic para la foto, barrido solo para un desplazamiento. Si la escena ya tiene un sonido expresivo, úsalo. Evita poner un efecto en cada palabra. −18 dB es una reducción inicial de ganancia sobre el archivo, no un nivel absoluto ni una garantía de volumen. Revisa en altavoz de celular y audífonos, evita picos saturados y conserva el espacio antes del remate.

## Cuando se necesite más que el montaje automático

| Necesidad | Procedimiento en After Effects o un editor por capas | Alternativa con celular |
|---|---|---|
| Texto detrás del sujeto | Duplicar plano, aislar sujeto en capa superior, poner texto entre capas y revisar el contorno en movimiento | Escribir la palabra en papel y dejar que el actor pase delante |
| Descubrir una pista | Animar una máscara siguiendo el dedo, con el dato cubierto hasta el giro | Retirar una nota adhesiva en cámara |
| Profundidad | Separar fondo, foto y etiqueta. Desplazar la capa próxima más que la lejana | Deslizar el celular a un lado de dos objetos situados a distinta distancia |
| Transformación | Cortar al empatar posición, tamaño y dirección de dos objetos | Alinear dos tomas con una marca en la mesa |
| Movimiento escalonado | Aplicar Posterize Time solo a la precomposición gráfica | Mover el papel a mano y fotografiar cada posición |
| Trazado | Revelar el trazo sobre el recorrido real y parar al llegar al dato | Seguir una línea con marcador en una copia del documento |

En Remotion calcula un reloj local `const t = Math.floor(Math.max(0, frame - inicio) * fpsGrafico / fps) / fpsGrafico`. Usa ese valor para mover solo el recorte en CSS o un trazado SVG. Mantén el video a la velocidad de la composición, usa una semilla fija para texturas y coloca el sonido al mismo `inicio`. No uses tiempo de pared ni azar sin semilla. El script incluido cubre cortes, zoom fijo por toma, rótulos, recortes estáticos con oscilación, sonidos y subtítulos. Las máscaras con seguimiento, la rotoscopia, el 3D y la mezcla musical avanzada requieren trabajo adicional.

## Comprobación de entrega

Mira una vez sin sonido y otra escuchando sin mirar. Revisa el material en una pantalla pequeña, el orden de la evidencia, rostros, cortes de palabras, clics, lectura de cifras y posición de los controles de plataforma. Exporta una previa barata antes del máster H.264 y AAC. Con iPhone HDR o Dolby Vision revisa una conversión a SDR gestionada por color antes de usar el render básico. No des por hecho que cambiar el formato de píxel corrige el HDR.
