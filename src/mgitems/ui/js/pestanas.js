// Las pestañas: lo que cambia de una a otra (PESTANA) y cómo se cambia de pestaña.

// --- Pestañas: Agregar Items / Trucar Prenda ---

let vista = "agregar";

// Looks, Acciones y Trucar Prenda usan la misma pantalla (el Gaturro, los casilleros y el inventario), cada una
// con su documento: lo que se está editando en una queda guardado mientras se está en otra.
const PESTANAS_DEL_EDITOR = ["looks", "acciones", "trucar", "tiendas", "portales", "minijuegos", "fondos"];
const PESTANAS = ["agregar", "trucar", "looks", "acciones", "tiendas", "portales", "minijuegos", "fondos", "monedas", "nivel", "terminator"];
// Monedas y Nivel: un número y su Encode (js/cantidades.js).
const PESTANAS_DE_CANTIDAD = ["monedas", "nivel"];
// Tiendas, Portales y Minijuegos: cualquier Item que, puesto en la casa, hace lo mismo que un NPC del juego.
// Fondos: un objeto cuyo dibujo tiene varios cuadros, que muestra el elegido (comportamiento `painting`).
const PESTANAS_NPC = { tiendas: "tienda", portales: "portal", minijuegos: "minijuego", fondos: "fondo" };
const esFondos = () => vista === "fondos";

// Lo que cambia de una pestaña a otra: sus textos, cómo empieza un documento nuevo, qué hace «Aplicar» y sus
// guardados (Mis Looks, Mis acciones…: todos se guardan igual, con `api().guardados` y el tipo primero). Lo que una
// pestaña no dice, es como en Looks (`dePestana`).
// Los pasos de cada pestaña (la guía de arriba): [qué hacer, si ya está hecho].
const hayEncode = () => Boolean($("encode").value);
const conPiezas = () => Object.keys(lookActual.partes).length > 0;
const enLaLista = () => lookActual.lista.length > 0;
// Lo que significa lo mismo se dice igual en todas: «Item base:», «Elegí el Item base», «Aplicar…», «Agregá… a la lista».
const pestanaNpc = ({ tipo, el, lo, nuevo, mis, titulo, sub, nombre, tocaUno, lista, sinBase = "elegí uno",
                      documentoNuevo = () => nuevoNpc(), queHace = "Elegí qué hace",
                      hace = () => Boolean(lookActual.comportamiento) }) => ({
  generar: "Aplicar todos", aplicar: "Aplicar todos", alAplicar: () => convertirNpcs(),
  ayudaBase: "Es lo que vas a recibir: cualquier Item, de cualquier SWF. Llega a la casa y, al tocarlo, hace lo que elegiste.",
  pasos: () => [["Elegí el Item base", Boolean(lookActual.base)], [queHace, hace()], ["Agregalo a la lista", enLaLista()],
                ["Aplicá todos", hayEncode()], ["Agregá al juego", false]],
  nombre, tocaUno, lista, sinBase, nuevo: documentoNuevo, guardados: { tipo, el, lo, nuevo, mis, titulo, sub },
});
const PESTANA = {
  agregar: {
    generar: "Generar Encode",
    pasos: () => [["Elegí los Items", items.length > 0], ["Agregá al juego", false]], // el Encode se genera al agregar
  },
  looks: {
    generar: "Aplicar Look", aplicar: "Aplicar Look", nombre: "NOMBRE DEL LOOK", tocaUno: "un Look",
    pasos: () => [["Elegí las Piezas", conPiezas()], ["Aplicá el Look", hayEncode()], ["Agregá al juego", false]],
    // Sin Item base, al aplicar se elige uno solo (y el Look del juego no lo usa).
    sinBase: "se elige solo al aplicar", nuevo: () => nuevoLook(), alAplicar: () => aplicarLook(),
    ayudaBase: "Es lo que vas a recibir: una Prenda o un Item de mochila, de cualquier SWF.",
    capas: true, // el pincel abre el menú del juego para personalizar, con «Configura tus accesorios»
    guardados: { tipo: "look", el: "el Look", lo: "lo", nuevo: "Look nuevo", mis: "Mis Looks", titulo: "GUARDA TU LOOK", sub: "GUARDA TUS LOOKS FAVORITOS" },
  },
  acciones: {
    generar: "Aplicar acción", aplicar: "Aplicar acción",
    pasos: () => [["Elegí la animación", Boolean(lookActual.animacion)], ["Elegí el Item base", Boolean(lookActual.base)],
                  ["Aplicá la acción", hayEncode()], ["Agregá al juego", false]], nombre: "NOMBRE DE LA ACCIÓN", tocaUno: "una acción", sinBase: "elegí uno",
    ayudaBase: "Es lo que vas a recibir: cualquier Item, de cualquier SWF. Llega a la mochila y hace la acción cada vez que lo usás.",
    nuevo: () => nuevaAccion(), alAplicar: () => aplicarAccion(),
    guardados: { tipo: "accion", el: "la acción", lo: "la", nuevo: "Acción nueva", mis: "Mis acciones", titulo: "GUARDA TU ACCIÓN",
                 sub: "GUARDA TUS ACCIONES FAVORITAS" },
  },
  trucar: {
    generar: "Aplicar todas", aplicar: "Aplicar todas", nombre: "NOMBRE DE LA PRENDA TRUCADA",
    tocaUno: "una Prenda trucada", sinBase: "elegí uno", nuevo: () => nuevaPrendaATrucar(),
    ayudaBase: "Es lo que vas a recibir: una Prenda o un Item de mochila, de cualquier SWF, que en vez de su dibujo muestra la Pieza elegida.",
    alAplicar: () => trucarPrenda(),
    capas: false, // lleva una sola Pieza: el pincel abre directo «Customiza tu ropa»
    pasos: () => [["Elegí el Item base", Boolean(lookActual.base)], ["Elegí la Pieza", conPiezas()], ["Agregala a la lista", enLaLista()],
                  ["Aplicá todas", hayEncode()], ["Agregá al juego", false]],
    guardados: { tipo: "trucada", el: "la Prenda trucada", lo: "la", nuevo: "Prenda trucada nueva", mis: "Mis Prendas trucadas",
                 titulo: "GUARDA TU PRENDA TRUCADA", sub: "GUARDA TUS PRENDAS TRUCADAS FAVORITAS" },
  },
  tiendas: pestanaNpc({ tipo: "tienda", el: "la tienda", lo: "la", nuevo: "Tienda nueva", mis: "Mis tiendas", titulo: "GUARDA TU TIENDA",
                        sub: "GUARDA TUS TIENDAS FAVORITAS", nombre: "NOMBRE DE LA TIENDA", tocaUno: "una tienda", lista: "Tiendas" }),
  portales: pestanaNpc({ tipo: "portal", el: "el portal", lo: "lo", nuevo: "Portal nuevo", mis: "Mis portales", titulo: "GUARDA TU PORTAL",
                         sub: "GUARDA TUS PORTALES FAVORITOS", nombre: "NOMBRE DEL PORTAL", tocaUno: "un portal", lista: "Portales" }),
  minijuegos: pestanaNpc({ tipo: "minijuego", el: "el minijuego", lo: "lo", nuevo: "Minijuego nuevo", mis: "Mis minijuegos",
                           titulo: "GUARDA TU MINIJUEGO", sub: "GUARDA TUS MINIJUEGOS FAVORITOS", nombre: "NOMBRE DEL MINIJUEGO",
                           tocaUno: "un minijuego", lista: "Minijuegos" }),
  fondos: pestanaNpc({ tipo: "fondo", el: "el fondo", lo: "lo", nuevo: "Fondo nuevo", mis: "Mis fondos", titulo: "GUARDA TU FONDO",
                       sub: "GUARDA TUS FONDOS FAVORITOS", nombre: "NOMBRE DEL FONDO", tocaUno: "un fondo", lista: "Fondos",
                       sinBase: "elegí uno de la derecha",
                       documentoNuevo: () => nuevoFondo(), queHace: "Elegí el fondo",
                       hace: () => lookActual.cuadro != null }),
  monedas: {
    generar: "Generar Encode",
    pasos: () => [["Generá el Encode", hayEncode()], ["Agregá al juego", false]],
  },
  nivel: {
    generar: "Generar Encode",
    pasos: () => [["Elegí el nivel y generá el Encode", hayEncode()], ["Agregá al juego", false]],
  },
  terminator: {
    pasos: () => [
      ["Cargá los objetos", terminatorCargado],
      ["Elegí qué desbloquear", terminatorSeleccion.length > 0],
      ["Aplicá al juego", false],
    ],
  },
};
const dePestana = (pestana = vista) => ({ ...PESTANA.looks, ...PESTANA[pestana] });
const esNpc = (pestana = vista) => pestana in PESTANAS_NPC;
// Dónde el Item base puede ser cualquier Item (se convierte en lo que hace falta: ADR 0007).
const cualquierItem = () => esNpc() || vista === "acciones";
const documentos = {};
let pestanaDelDocumento = "looks"; // de qué pestaña es `lookActual`

function cambiarVista(nueva) {
  if (PESTANAS_DEL_EDITOR.includes(nueva) && nueva !== pestanaDelDocumento) {
    documentos[pestanaDelDocumento] = lookActual;
    lookActual = documentos[nueva] ?? documentoNuevo(nueva);
    pestanaDelDocumento = nueva;
    casilleroMarcado = null;
    lookElegido = null;
    looksGuardados = [];
  }
  vista = nueva;
  const pantalla = PESTANAS_DEL_EDITOR.includes(vista) ? "looks" : vista;
  for (const nombre of ["agregar", "looks", ...PESTANAS_DE_CANTIDAD, "terminator"]) $(`vista-${nombre}`).hidden = nombre !== pantalla;
  for (const nombre of PESTANAS) $(`pestana-${nombre}`).setAttribute("aria-selected", String(nombre === vista));
  document.querySelector("main").classList.toggle("modo-looks", pantalla === "looks");
  document.querySelector("main").classList.toggle("modo-acciones", vista === "acciones");
  document.querySelector("main").classList.toggle("modo-trucar", vista === "trucar");
  document.querySelector("main").classList.toggle("modo-npc", esNpc());
  document.querySelector("main").classList.toggle("modo-fondos", esFondos());
  document.querySelector("main").classList.toggle("modo-cantidad", PESTANAS_DE_CANTIDAD.includes(vista));
  document.querySelector("main").classList.toggle("modo-terminator", vista === "terminator");
  $("aplicar-look").textContent = dePestana().aplicar;
  $("nombre-look").placeholder = dePestana().nombre;
  document.querySelector("main").classList.toggle("modo-agregar", vista === "agregar");
  $("items-a-recibir").hidden = vista !== "agregar";
  $("generar").textContent = dePestana().generar;
  avisarLista("");
  mostrarEncode(null);
  if (!pestanaConGaturro()) cerrarElDeLaTarjetaAlRato();
  return cargarParaLaVista();
}

for (const nombre of PESTANAS) $(`pestana-${nombre}`).addEventListener("click", () => cambiarVista(nombre));

// --- La ventana del Item base: cómo se ve cada uno ---

const filaConImagen = (o) => [elementoIcono(o.ruta), etiqueta(o.clase, "nombre")];
// Un Item base: dónde queda en el juego.
const filaDeBase = (o) => [
  ...filaConImagen(o),
  ...(basesDeTodos ? [etiqueta(swfDeRuta(o.ruta), "ayuda swf-base")] : []),
  conIcono({ mochila: "backpack", prenda: "t-shirt", casa: "house" }[o.tipo] ?? "package",
           { mochila: "mochila", prenda: "guardarropa", casa: "casa" }[o.tipo] ?? o.tipo,
           `ayuda tipo-${o.tipo === "mochila" ? "mochila" : "prenda"}`),
];
