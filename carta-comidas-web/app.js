/* Capriccio · Carta de comidas — interacciones */
(function () {
  "use strict";

  const html = document.documentElement;
  const reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------------- Tema ---------------- */
  const TEMAS = ["salon", "noche", "jardin"];
  const COLORES_TEMA = { salon: "#f9eee8", noche: "#140d0f", jardin: "#eff3e7" };
  const botonesTema = Array.from(document.querySelectorAll("[data-tema-btn]"));

  function aplicarTema(tema, guardar) {
    if (!TEMAS.includes(tema)) tema = "salon";
    html.setAttribute("data-tema", tema);
    botonesTema.forEach((b) => {
      b.setAttribute("aria-pressed", String(b.dataset.temaBtn === tema));
    });
    const meta = document.querySelector('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", COLORES_TEMA[tema]);
    if (guardar !== false) {
      try { localStorage.setItem("carta-tema", tema); } catch (e) {}
    }
  }

  let temaGuardado = "salon";
  try { temaGuardado = localStorage.getItem("carta-tema") || "salon"; } catch (e) {}
  aplicarTema(temaGuardado, false);
  botonesTema.forEach((b) => {
    b.addEventListener("click", () => aplicarTema(b.dataset.temaBtn));
  });

  /* ---------------- Referencias ---------------- */
  const input = document.getElementById("buscar");
  const barra = document.getElementById("barra-resultados");
  const barraTexto = document.getElementById("resultado-texto");
  const limpiar = document.getElementById("limpiar-busqueda");
  const vacio = document.getElementById("sin-resultados");
  const vacioTexto = document.getElementById("sin-resultados-texto");
  const topbar = document.getElementById("topbar");
  const btnAbrirBuscar = document.getElementById("abrir-buscar");
  const btnCerrarBuscar = document.getElementById("cerrar-buscar");
  const secciones = Array.from(document.querySelectorAll(".seccion"));
  const enlaces = Array.from(document.querySelectorAll("[data-nav]"));

  /* ---------------- Búsqueda ---------------- */
  function normalizar(texto) {
    return (texto || "")
      .toString()
      .toLowerCase()
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .replace(/\s+/g, " ")
      .trim();
  }

  function escaparHtml(texto) {
    return texto.replace(/[&<>"']/g, (c) => (
      { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]
    ));
  }

  const seccionesInfo = secciones.map((sec) => {
    const tituloEl = sec.querySelector(".sec-cab h2");
    const tituloNorm = normalizar(tituloEl ? tituloEl.textContent : "");
    const entradas = Array.from(sec.querySelectorAll(".plato, .grupo")).map((el) => (
      el.classList.contains("grupo")
        ? { tipo: "grupo", el }
        : { tipo: "plato", el, texto: normalizar(el.textContent) }
    ));
    return {
      el: sec,
      id: sec.id,
      tituloNorm,
      entradas,
      platos: entradas.filter((e) => e.tipo === "plato").length,
    };
  });

  let activoActual = null;

  function aplicarFiltro(valor) {
    const q = normalizar(valor);
    const tokens = q ? q.split(" ") : [];
    const hayFiltro = q.length > 0;
    let total = 0;

    seccionesInfo.forEach((sec) => {
      const seccionCoincide = hayFiltro && tokens.every((t) => sec.tituloNorm.includes(t));
      let visibles = 0;
      let hayPlatoDespues = false;

      for (let i = sec.entradas.length - 1; i >= 0; i -= 1) {
        const e = sec.entradas[i];
        if (e.tipo === "plato") {
          const ok = !hayFiltro || seccionCoincide || tokens.every((t) => e.texto.includes(t));
          e.el.classList.toggle("oculto", !ok);
          if (ok) {
            visibles += 1;
            hayPlatoDespues = true;
          }
        } else {
          e.el.classList.toggle("oculto", !hayPlatoDespues);
          hayPlatoDespues = false;
        }
      }

      sec.el.classList.toggle("oculto", visibles === 0);
      total += visibles;
    });

    html.classList.toggle("filtrando", hayFiltro);
    if (barra) barra.classList.toggle("visible", hayFiltro);
    if (barraTexto && hayFiltro) {
      barraTexto.innerHTML = "<b>" + total + "</b> " + (total === 1 ? "plato" : "platos") +
        " para “" + escaparHtml(valor.trim().replace(/\s+/g, " ")) + "”";
    }
    if (vacio) vacio.classList.toggle("visible", hayFiltro && total === 0);
    if (vacioTexto && hayFiltro && total === 0) {
      vacioTexto.textContent = "No encontramos “" + valor.trim().replace(/\s+/g, " ") +
        "”. Prueba con otra palabra o elige una sugerencia.";
    }

    if (hayFiltro) {
      const primera = seccionesInfo.find((s) => !s.el.classList.contains("oculto"));
      if (primera) marcarActivo(primera.id);
    } else {
      onScroll();
    }
  }

  function abrirBusqueda() {
    if (!topbar || !btnAbrirBuscar) return;
    topbar.classList.add("buscar-abierto");
    btnAbrirBuscar.setAttribute("aria-expanded", "true");
    if (input) window.setTimeout(() => input.focus(), 40);
  }

  function cerrarBusqueda() {
    if (!topbar) return;
    topbar.classList.remove("buscar-abierto");
    if (btnAbrirBuscar) btnAbrirBuscar.setAttribute("aria-expanded", "false");
  }

  function altoSticky() {
    const tb = document.getElementById("topbar");
    const ch = document.getElementById("chips");
    let h = tb ? tb.offsetHeight : 0;
    if (ch && window.getComputedStyle(ch).display !== "none") h += ch.offsetHeight;
    return h || 68;
  }

  function irAResultados() {
    const destino = document.getElementById("barra-resultados") || document.getElementById("secciones");
    if (!destino) return;
    const y = destino.getBoundingClientRect().top + window.scrollY - altoSticky() - 10;
    window.scrollTo({ top: Math.max(0, y), behavior: reduceMotion ? "auto" : "smooth" });
  }

  if (input) {
    input.addEventListener("input", () => aplicarFiltro(input.value));
    input.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        e.preventDefault();
        if (input.value) {
          input.value = "";
          aplicarFiltro("");
        }
        cerrarBusqueda();
        input.blur();
      } else if (e.key === "Enter") {
        e.preventDefault();
        if (window.innerWidth <= 860) cerrarBusqueda();
        if (normalizar(input.value)) {
          irAResultados();
          input.blur();
        }
      }
    });
  }

  if (limpiar) {
    limpiar.addEventListener("click", () => {
      if (input) {
        input.value = "";
        aplicarFiltro("");
        if (window.innerWidth > 860) input.focus();
      }
      cerrarBusqueda();
    });
  }

  if (btnAbrirBuscar) {
    btnAbrirBuscar.addEventListener("click", () => {
      if (topbar && topbar.classList.contains("buscar-abierto")) {
        cerrarBusqueda();
      } else {
        abrirBusqueda();
      }
    });
  }
  if (btnCerrarBuscar) {
    btnCerrarBuscar.addEventListener("click", () => {
      cerrarBusqueda();
      if (input) input.blur();
    });
  }

  document.addEventListener("click", (e) => {
    if (!topbar || !topbar.classList.contains("buscar-abierto")) return;
    if (!topbar.contains(e.target)) cerrarBusqueda();
  });

  document.querySelectorAll("[data-sugerencia]").forEach((b) => {
    b.addEventListener("click", () => {
      if (!input) return;
      input.value = b.dataset.sugerencia || "";
      aplicarFiltro(input.value);
      if (window.innerWidth > 860) {
        input.focus();
      } else {
        cerrarBusqueda();
        irAResultados();
      }
    });
  });

  document.addEventListener("keydown", (e) => {
    const activo = document.activeElement;
    const escribiendo = activo && (
      activo.tagName === "INPUT" || activo.tagName === "TEXTAREA" || activo.isContentEditable
    );
    if (e.key === "/" && !escribiendo && input) {
      e.preventDefault();
      if (window.innerWidth <= 860) abrirBusqueda();
      else input.focus();
    }
  });

  /* ---------------- Navegación activa ---------------- */
  function centrarChip(a) {
    const tira = a.closest(".chips-movil");
    if (!tira) return;
    const destino = a.offsetLeft - (tira.clientWidth - a.offsetWidth) / 2;
    tira.scrollTo({ left: Math.max(0, destino), behavior: reduceMotion ? "auto" : "smooth" });
  }

  function marcarActivo(id) {
    if (id === activoActual) return;
    activoActual = id;
    enlaces.forEach((a) => {
      const activo = a.getAttribute("href") === "#" + id;
      a.classList.toggle("activo", activo);
      if (activo) {
        a.setAttribute("aria-current", "true");
        centrarChip(a);
      } else {
        a.removeAttribute("aria-current");
      }
    });
  }

  function seccionEnVista() {
    const line = altoSticky() + 26;
    let actual = null;
    let primera = null;
    for (const s of secciones) {
      if (s.classList.contains("oculto")) continue;
      if (!primera) primera = s.id;
      if (s.getBoundingClientRect().top <= line + 80) actual = s.id;
      else break;
    }
    return actual || primera;
  }

  enlaces.forEach((a) => {
    a.addEventListener("click", () => {
      if (input && input.value.trim()) {
        input.value = "";
        aplicarFiltro("");
      }
      cerrarBusqueda();
      const href = a.getAttribute("href") || "";
      if (href.charAt(0) === "#") marcarActivo(href.slice(1));
    });
  });

  let ticking = false;
  function onScroll() {
    if (ticking) return;
    ticking = true;
    window.requestAnimationFrame(() => {
      ticking = false;
      if (topbar) topbar.classList.toggle("con-sombra", window.scrollY > 8);
      if (!html.classList.contains("filtrando")) {
        const id = seccionEnVista();
        if (id) marcarActivo(id);
      }
    });
  }

  window.addEventListener("scroll", onScroll, { passive: true });
  window.addEventListener("resize", () => {
    if (window.innerWidth > 860) cerrarBusqueda();
    onScroll();
  });

  onScroll();
})();
