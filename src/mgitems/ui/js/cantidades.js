// Monedas y Nivel: se elige un número (con los botones o escribiéndolo) y se genera el Encode que lo da en el juego.
// Lo que cambia de una a otra: qué le pide al núcleo cada botón y entre qué números se puede elegir (los del campo).
const CANTIDADES = {
  monedas: { botones: { "generar-monedas": (n) => api().dar_monedas(n) }, noVale: "Escribí una cantidad mayor que 0." },
  nivel: {
    botones: { "generar-nivel": (n) => api().dar_nivel(n), "objeto-nivel": (n) => api().objeto_de_nivel(n) },
    noVale: "Escribí un nivel del 1 al 99.",
  },
};

for (const [nombre, { botones, noVale }] of Object.entries(CANTIDADES)) {
  const vista = $(`vista-${nombre}`);
  const campo = $(`cantidad-${nombre}`);
  const chips = vista.querySelectorAll(".chip-cantidad");
  const mensaje = $(`mensaje-${nombre}`);
  const valido = (n) => !isNaN(n) && n >= Number(campo.min) && n <= Number(campo.max);

  // El número grande de arriba y el botón que coincide con lo escrito.
  const mostrar = () => {
    const n = parseInt(campo.value, 10);
    $(`pantalla-${nombre}`).textContent = valido(n) ? n.toLocaleString("es") : "—";
    for (const chip of chips) chip.classList.toggle("activo", chip.dataset.cantidad === campo.value);
  };

  for (const chip of chips) {
    chip.addEventListener("click", () => {
      campo.value = chip.dataset.cantidad;
      mostrar();
    });
  }
  campo.addEventListener("input", mostrar);

  for (const [boton, pedir] of Object.entries(botones)) {
    $(boton).addEventListener("click", async () => {
      const n = parseInt(campo.value, 10);
      if (!valido(n)) return avisar(mensaje, noVale, "advertencia");
      const resultado = await trabando(() => pedir(n));
      if (!resultado.ok) return avisar(mensaje, resultado.error, "error");
      mostrarEncode(resultado);
      avisar(mensaje, "");
    });
  }

  mostrar();
}
