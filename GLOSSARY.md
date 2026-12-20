# Mundo Gaturro Items

Herramienta para que cualquier jugador de Mundo Gaturro obtenga, trucque y combine Items en su cuenta, sin conocimientos técnicos. Los términos del juego se toman tal como aparecen en el código y los datos de Mundo Gaturro.

## Items y ropa

**Item**:
Cualquier cosa que puede estar en el inventario de un jugador. Se identifica por su ruta `<swf>.<Clase>` (ej. `clothes1.remera5`, `costumes.costumeUnicornio`).
_Avoid_: Objeto, asset

**SWF de assets**:
Archivo del juego que agrupa muchos Items de una categoría (ej. `clothes1`, `costumes`, `virtualGoods`).
_Avoid_: archivo de ropa

**Prenda**:
Un Item que se viste: el juego lo modela como `ClothMamboAsset` y declara qué Pieza muestra en cada Parte del cuerpo.
_Avoid_: Ropa, objeto

**Pieza**:
El dibujo que se ve sobre el Gaturro cuando una Prenda está puesta; en el juego es la clase con sufijo `_on` (ej. `remera5_on`, `remera5_brazo_on`). Cualquier Pieza se puede mostrar en cualquier Parte del cuerpo.
_Avoid_: vestimenta (en la interfaz se aclara entre paréntesis)

**Parte del cuerpo**:
Un lugar del Gaturro donde va una Pieza. Nombres del juego: `hats`, `hairs`, `mouths`, `neck`, `accesories`, `cloth`, `clothBack`, `leg`, `foot`, `arm`, `grip`, `gripFore` (y otras menos comunes), y las capas de arriba de las cinco primeras (`hats2`, `accesories2`…: ver Capa).
_Avoid_: slot, zona

**Gaturro en vivo**:
El Gaturro del juego corriendo dentro del programa con el código del juego: recibe los mismos atributos que un avatar (Piezas, transporte, efecto de cabeza, colores, emoción, acción) y se ve y se anima como en el juego. Es el de la tarjeta de Looks, Trucar Prenda y Acciones, el escenario de los guardados y «Elige tus colores» (ADR 0009).
_Avoid_: preview, visor

**Personalización** (de una Pieza):
Los colores por capa (o quitar una capa, con su saturación) y el ajuste (mover, girar, escalar) de una Pieza del Look, como los guarda el «Customiza tu ropa» del juego: en el mismo texto de la Pieza (`pack.Clase_on,colores//x,y,rotación,escala`). Se edita con el editor del juego, en vivo, y viaja con el Look a la vista previa, a la entrega y a los guardados (ADR 0009).
_Avoid_: customización

**Capa** (de una Parte):
Una de las hasta tres Piezas que van una arriba de la otra en Sombrero, Pelo, Accesorio, Boca o Cuello, como en «Configura tus accesorios» del juego: la Parte es la capa 1, y las de arriba son otras Partes (`hats2`, `hats3`…). Se ponen con esa ventana del juego, en vivo, o desde el casillero de la Parte: marcado, los botones 1 · 2 · 3 eligen la capa. El casillero dice cuántas hay arriba, y si se saca una, las de arriba bajan (ADR 0009). No confundir con las capas de color de una Pieza (sus formas, que pinta «Customiza tu ropa»: ver Personalización).
_Avoid_: slot, nivel

**Animado** (un Item o una Pieza):
Que en el juego se ve moviéndose: su dibujo cambia de un cuadro a otro (él o un clip de adentro), o es un Item que le pone al Gaturro una Pieza animada (lo que viste, su efecto de cabeza, el vehículo de un transporte). No cuentan los cuadros con rótulo, que son estados que el juego elige (las versiones de un zapato), ni lo que su código frena en el primer cuadro (un fondo). Lo anota el índice de Piezas (`animadas`); los SWF que no están en él se analizan en la computadora. En las listas lo marca un rollo de película, y el botón con el mismo rollo muestra solo lo animado.
_Avoid_: con movimiento

## Truqueo

**Prenda trucada**:
Un Item base modificado para mostrar una sola Pieza (cualquiera, de cualquier SWF) en una sola Parte del cuerpo (cualquiera); por ejemplo, una máscara en la mano. Si el Item base es una Prenda, se ve al ponérsela; si es un Item de mochila, al usarlo. Los demás jugadores la ven así y se puede intercambiar. Varias se reciben juntas en un mismo Encode, cada una con otro Item base.
_Avoid_: Item trucado, objeto trucado

**Prenda cortada**:
Una sola parte de una Prenda que tiene varias, usada sola: el pantalón de un traje, la remera sin sus mangas. Así se dice en el juego. La búsqueda por imagen la reconoce porque compara también con cada Pieza dibujada puesta, y muestra la Prenda entera con la marca «Cortado».
_Avoid_: parte suelta, pieza recortada

**Item base**:
El Item existente que se modifica para crear una Prenda trucada o materializar un Look; de él toma su nombre e ícono en el juego. Puede ser una Prenda (queda en el guardarropa) o un Item de mochila; para una acción, una tienda, un portal o un minijuego, cualquier Item, que se convierte en lo que hace falta (ADR 0007). No puede ser una Prenda de `clothes1`, la ropa personalizable del juego: el servidor no guarda lo trucado y, al volver a entrar, vuelve a ser la original.
_Avoid_: Prenda base (ya no es siempre una Prenda)

**Item de mochila**:
Un Item usable o consumible (poción, bebida, comida) que queda en la mochila; al usarlo aplica sus efectos al Gaturro. Como Item base, al usarlo te pone las Piezas.
_Avoid_: consumible (a secas), objeto de mochila

**Look** _(provisional)_:
Un conjunto de Piezas asignadas a varias Partes del cuerpo a la vez, con nombre, que se materializa en el juego como un Item base modificado (normalmente un Item de mochila). Se guarda y se comparte como archivo; con él se puede volver a generar. Guarda también los colores y la emoción del Gaturro. Llega al juego como **Look del juego** (lo de abajo) o, sin esa casilla, como un Item base trucado (que no lleva colores ni emoción).
_Avoid_: Outfit, conjunto

**Look del juego**:
Un Look guardado del propio juego, como los de «Guarda tu Look»: un Item de mochila `food.almond.<milisegundos>` con `attr_<parte>`, `attr_color1…4`, `attr_emote` y `look = true`. Se elige en la ventana de Looks del juego y pone todo junto, sin trucar ninguna Prenda. El juego guarda hasta 8; el transporte y el efecto de cabeza no viajan en él.
_Avoid_: outfit del juego

**Archivo de Look**:
Un Look guardado en un archivo para pasárselo a otra persona, que lo importa a sus Looks y lo aplica (los SWF que le falten se descargan solos).
_Avoid_: Look exportado, preset

**NPC** (de la casa):
Un Item que, puesto en la casa, hace lo mismo que un personaje del juego al tocarlo: abrir una tienda (catálogo), llevar a otra sala (portal) o abrir un minijuego. Puede ser cualquier Item de cualquier SWF (menos las Prendas de `clothes1`): llega a la casa con su dibujo y su nombre. Es una tienda, un portal o un minijuego según su comportamiento.
_Avoid_: tienda trucada, NPC trucado

**Comportamiento**:
Lo que hace un NPC, por su nombre en el juego (`behavior`, ej. `brujaMesa`, `magia/portal`): el guion `npc/<comportamiento>.npc` que corre al tocarlo.
_Avoid_: behavior (en la interfaz), script de NPC

**Fondo**:
Un objeto de la casa cuyo dibujo tiene varios **cuadros** y muestra el que se eligió, para todos los que entran y para siempre (ej. `socialNetBackgrounds.SocialNetBackgrounds`, 23 fondos, dos de playa). Es un NPC con el comportamiento `painting` del juego: el dueño lo cambia al siguiente cuadro tocándolo. Solo sirven los dibujos que se quedan quietos en el primer cuadro; los demás son animaciones.
_Avoid_: painting (en la interfaz), cuadro trucado

## Entrega al juego

**Script**:
Un programa en el lenguaje de los NPC del juego (`INICIO: DO`, `inventory.add`, `after`, …) que el juego ejecuta al activar un NPC.

**Encode**:
Un Script codificado en Base64, listo para que el juego lo cargue. Es la unidad que se guarda, se importa y se comparte.
_Avoid_: Payload, txt

## Juego

**Nivel** (del jugador):
El del juego, del 1 al 99: sale de sumar la experiencia de sus tres habilidades (`level/social`, `level/competitive`, `level/explorer`, atributos del Gaturro) y compararla con la tabla del cliente (`ProfileStats`). La pestaña Nivel arma un Encode que reemplaza esas tres por la experiencia del nivel elegido, repartida en partes iguales, y termina con un `levelup.explorer 10` para que el juego lo muestre en el momento (con su cartel y premio si sube). No confundir con las capas de una Parte (ver Capa).
