const selector = document.querySelector("[data-image-picker]");
const archivo = selector.querySelector('input[type="file"]');
const etiqueta = selector.querySelector(".image-picker-label");
const icono = selector.querySelector(".image-picker-art .ui-icon");
const vistaPrevia = selector.querySelector("[data-image-preview]");
const nombre = selector.querySelector("[data-image-name]");
const info = selector.querySelector("[data-image-info]");
const accion = selector.querySelector("[data-image-action]");
const quitar = selector.querySelector("[data-image-remove]");
const estado = document.getElementById("estado-imagen");
const formato = new Intl.NumberFormat("es", { maximumFractionDigits: 1 });
let urlPrevia;

function actualizarImagen() {
  if (urlPrevia) URL.revokeObjectURL(urlPrevia);
  urlPrevia = undefined;
  vistaPrevia.hidden = true;
  vistaPrevia.removeAttribute("src");
  icono.removeAttribute("hidden");

  const imagen = archivo.files[0];
  selector.classList.toggle("has-image", Boolean(imagen));
  quitar.hidden = !imagen;
  nombre.textContent = imagen ? imagen.name : "Selecciona una imagen";
  accion.textContent = imagen ? "Cambiar" : "Elegir archivo";
  info.textContent = "JPG o PNG";
  estado.textContent = "";
  if (!imagen) return;

  const megabytes = imagen.size / (1024 * 1024);
  info.textContent = megabytes >= 1
    ? `${formato.format(megabytes)} MB`
    : `${formato.format(imagen.size / 1024)} KB`;
  estado.textContent = `Imagen seleccionada: ${imagen.name}`;
  urlPrevia = URL.createObjectURL(imagen);
  vistaPrevia.src = urlPrevia;
}

vistaPrevia.addEventListener("load", () => {
  if (!urlPrevia) return;
  vistaPrevia.hidden = false;
  icono.setAttribute("hidden", "");
});
vistaPrevia.addEventListener("error", () => {
  if (!urlPrevia) return;
  info.textContent = "Vista previa no disponible";
  estado.textContent = "No se pudo mostrar la vista previa de la imagen.";
});
archivo.addEventListener("change", actualizarImagen);
quitar.addEventListener("click", () => {
  archivo.value = "";
  actualizarImagen();
  archivo.focus();
  estado.textContent = "Imagen retirada.";
});
selector.classList.add("image-picker-ready");
etiqueta.hidden = false;
actualizarImagen();
