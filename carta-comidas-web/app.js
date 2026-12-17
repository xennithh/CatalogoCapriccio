/* Capriccio · Carta de comidas — interacciones */
(function () {
  "use strict";

  const html = document.documentElement;

  /* ---------------- Tema ---------------- */
  const TEMAS = ["salon", "noche", "jardin"];
  const botonesTema = Array.from(document.querySelectorAll("[data-tema-btn]"));

  function aplicarTema(tema) {
    if (!TEMAS.includes(tema)) tema = "salon";
    html.setAttribute("data-tema", tema);
    botonesTema.forEach((b) => {
      b.setAttribute("aria-pressed", String(b.dataset.temaBtn === tema));
    });
    const color = getComputedStyle(html).getPropertyValue("--bg").trim();
    const meta = document.querySelector('meta[name="theme-color"]');
    if (meta && color) meta.setAttribute("content", color);
    try { localStorage.setItem("carta-tema", tema); } catch (e) {}
  }

  let guardado = "salon";
  try { guardado = localStorage.getItem("carta-tema") || "salon"; } catch (e) {}
  aplicarTema(guardado);

  botonesTema.forEach((b) => {
    b.addEventListener("click", () => aplicarTema(b.dataset.temaBtn));
  });

  /* ---------------- Buscador ---------------- */
  const input = document.getElementById("buscar");
  const barra = document.getElementById("barra-resultados");
  const barraTexto = document.getElementById("resultado-texto");
  const limpiar = document.getElementById("limpiar-busqueda");
  const vacio = document.getElementById("sin-resultados");
  const secciones = Array.from(document.querySelectorAll(".seccion"));

  function filtrar() {
    const q = (input.value || "").trim().toLowerCase();
    let total = 0;

    secciones.forEach((sec) => {
      let visibles = 0;
      let grupo = null;
      let grupoConPlatos = false;

      Array.from(sec.querySelectorAll(".grupo, .plato")).forEach((el) => {
        if (el.classList.contains("grupo")) {
          if (grupo) grupo.classList.toggle("oculto", !grupoConPlatos);
          grupo = el;
          grupoConPlatos = false;
          return;
        }
        const coincide = !q || el.textContent.toLowerCase().includes(q);
        el.classList.toggle("oculto", !coincide);
        if (coincide) {
          visibles += 1;
          grupoConPlatos = true;
        }
      });
      if (grupo) grupo.classList.toggle("oculto", !grupoConPlatos);

      sec.classList.toggle("oculto", visibles === 0);
      total += visibles;
    });

    const hayFiltro = q.length > 0;
    barra.classList.toggle("visible", hayFiltro);
    vacio.classList.toggle("visible", hayFiltro && total === 0);
    if (hayFiltro) {
      barraTexto.innerHTML = "<b>" + total + "</b> " + (total === 1 ? "plato" : "platos") +
        " para “" + input.value.trim() + "”";
    }
  }

  if (input) {
    input.addEventListener("input", filtrar);
    input.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        input.value = "";
        filtrar();
        input.blur();
      }
    });
  }
  if (limpiar) {
    limpiar.addEventListener("click", () => {
      input.value = "";
      filtrar();
      input.focus();
    });
  }

  document.addEventListener("keydown", (e) => {
    const activo = document.activeElement;
    const escribiendo = activo && (activo.tagName === "INPUT" || activo.tagName === "TEXTAREA");
    if (e.key === "/" && !escribiendo && input) {
      e.preventDefault();
      input.focus();
    }
  });

  /* ---------------- Navegación activa ---------------- */
  const enlaces = Array.from(document.querySelectorAll("[data-nav]"));

  function marcarActivo(id) {
    enlaces.forEach((a) => {
      const activo = a.getAttribute("href") === "#" + id;
      a.classList.toggle("activo", activo);
      if (activo) {
        a.setAttribute("aria-current", "true");
        const tira = a.closest(".chips-movil");
        if (tira) {
          const destino = a.offsetLeft - (tira.clientWidth - a.offsetWidth) / 2;
          tira.scrollTo({ left: Math.max(0, destino), behavior: "smooth" });
        }
      } else {
        a.removeAttribute("aria-current");
      }
    });
  }

  if ("IntersectionObserver" in window) {
    const observador = new IntersectionObserver(
      (entradas) => {
        const visibles = entradas
          .filter((e) => e.isIntersecting)
          .sort((a, b) => b.intersectionRatio - a.intersectionRatio);
        if (visibles.length) marcarActivo(visibles[0].target.id);
      },
      { rootMargin: "-25% 0px -60% 0px", threshold: [0.05, 0.25, 0.5] }
    );
    secciones.forEach((s) => observador.observe(s));
  }

})();
