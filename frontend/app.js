const API = ["localhost", "127.0.0.1"].includes(window.location.hostname)
  ? "https://fastapi-peliculas-4rrv.vercel.app"
  : window.location.origin;

const elemento = (id) => document.getElementById(id);

let token = "";
let idEdicion = null;

function mostrarMensaje(texto) {
  elemento("mensaje").textContent = texto;
}

async function ejecutar(accion) {
  try {
    await accion();
  } catch (error) {
    mostrarMensaje(error.message);
  }
}

// Envía peticiones a la API e incluye el JWT cuando hay una sesión.
async function peticion(ruta, metodo = "GET", datos) {
  const headers = {};

  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  if (datos !== undefined) {
    headers["Content-Type"] = "application/json";
  }

  const respuesta = await fetch(API + ruta, {
    method: metodo,
    headers,
    body: datos !== undefined ? JSON.stringify(datos) : undefined
  });

  const texto = await respuesta.text();
  let resultado;

  try {
    resultado = JSON.parse(texto);
  } catch {
    resultado = texto;
  }

  if (!respuesta.ok) {
    const detalle =
      resultado?.detail || resultado?.message || resultado;

    throw new Error(
      `Error ${respuesta.status}: ${
        typeof detalle === "string"
          ? detalle
          : JSON.stringify(detalle)
      }`
    );
  }

  return {
    datos: resultado,
    estado: respuesta.status
  };
}

function limpiarFormulario() {
  idEdicion = null;
  elemento("formPelicula").reset();
  elemento("tituloFormulario").textContent = "Registrar película";
}

// Coloca los datos de la película en el formulario para modificarlos.
function editar(pelicula) {
  idEdicion = pelicula.id;

  elemento("titulo").value = pelicula.title;
  elemento("descripcion").value = pelicula.overview;
  elemento("anio").value = pelicula.year;
  elemento("calificacion").value = pelicula.rating;
  elemento("categoria").value = pelicula.category;

  elemento("tituloFormulario").textContent =
    `Editar película ${pelicula.id}`;

  elemento("titulo").focus();
}

// Consulta las películas y construye las filas de la tabla.
async function cargarPeliculas() {
  const respuesta = await peticion("/movies");
  const tabla = elemento("peliculas");

  tabla.replaceChildren();

  for (const pelicula of respuesta.datos) {
    const fila = document.createElement("tr");

    const campos = [
      "id", "title", "overview", "year", "rating", "category"
    ];

    for (const campo of campos) {
      const celda = document.createElement("td");
      celda.textContent = pelicula[campo];
      fila.appendChild(celda);
    }

    const acciones = document.createElement("td");

    const botonEditar = document.createElement("button");
    botonEditar.textContent = "Editar";
    botonEditar.onclick = () => editar(pelicula);

    const botonEliminar = document.createElement("button");
    botonEliminar.textContent = "Eliminar";
    botonEliminar.className = "eliminar";

    botonEliminar.onclick = () => ejecutar(async () => {
      const confirmar = confirm(`¿Eliminar "${pelicula.title}"?`);

      if (!confirmar) return;

      const resultado = await peticion(
        `/movies/${pelicula.id}`,
        "DELETE"
      );

      if (idEdicion === pelicula.id) {
        limpiarFormulario();
      }

      await cargarPeliculas();

      mostrarMensaje(
        `DELETE ${resultado.estado}: ${resultado.datos.message}`
      );
    });

    acciones.append(botonEditar, botonEliminar);
    fila.appendChild(acciones);
    tabla.appendChild(fila);
  }

  if (respuesta.datos.length === 0) {
    const fila = tabla.insertRow();
    const celda = fila.insertCell();

    celda.colSpan = 7;
    celda.textContent = "Todavía no hay películas registradas.";
  }
}

// Inicia sesión y guarda el token en la memoria de la página.
elemento("formLogin").addEventListener("submit", (evento) => {
  evento.preventDefault();

  ejecutar(async () => {
    mostrarMensaje("Iniciando sesión...");

    const respuesta = await peticion("/login", "POST", {
      email: elemento("email").value,
      password: elemento("password").value
    });

    token = respuesta.datos;
    elemento("password").value = "";

    elemento("acceso").hidden = true;
    elemento("catalogo").hidden = false;

    mostrarMensaje(
      `POST /login ${respuesta.estado}: sesión iniciada.`
    );

    await cargarPeliculas();
  });
});

// Registra una película o actualiza la seleccionada.
elemento("formPelicula").addEventListener("submit", (evento) => {
  evento.preventDefault();

  ejecutar(async () => {
    const pelicula = {
      title: elemento("titulo").value,
      overview: elemento("descripcion").value,
      year: Number(elemento("anio").value),
      rating: Number(elemento("calificacion").value),
      category: elemento("categoria").value
    };

    const metodo = idEdicion === null ? "POST" : "PUT";

    const ruta = idEdicion === null
      ? "/movies/"
      : `/movies/${idEdicion}`;

    const respuesta = await peticion(ruta, metodo, pelicula);

    limpiarFormulario();
    await cargarPeliculas();

    mostrarMensaje(
      `${metodo} ${respuesta.estado}: ${respuesta.datos.message}`
    );
  });
});

elemento("consultar").onclick = () => ejecutar(async () => {
  await cargarPeliculas();
  mostrarMensaje("GET 200: consulta realizada correctamente.");
});

elemento("cancelar").onclick = limpiarFormulario;

elemento("salir").onclick = () => {
  token = "";
  limpiarFormulario();
  elemento("peliculas").replaceChildren();

  elemento("catalogo").hidden = true;
  elemento("acceso").hidden = false;

  mostrarMensaje("Sesión cerrada.");
};
