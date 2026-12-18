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
  const barraProgreso = document.getElementById("cinta-progreso");
  const btnArriba = document.getElementById("volver-arriba");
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
    return String(texto).replace(/[&<>"']/g, (c) => (
      { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]
    ));
  }

  let seccionesInfo = [];

  function construirIndice() {
    seccionesInfo = secciones.map((sec) => {
      const tituloEl = sec.querySelector(".sec-cab h2");
      const tituloNorm = normalizar(tituloEl ? tituloEl.textContent : "");
      const entradas = Array.from(sec.querySelectorAll(".plato, .grupo")).map((el) => (
        el.classList.contains("grupo")
          ? { tipo: "grupo", el }
          : {
              tipo: "plato",
              el,
              retirado: el.classList.contains("retirado"),
              texto: normalizar(el.textContent),
            }
      ));
      return {
        el: sec,
        id: sec.id,
        tituloNorm,
        entradas,
        platos: entradas.filter((e) => e.tipo === "plato" && !e.retirado).length,
      };
    });
  }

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
          const ok = !e.retirado && (
            !hayFiltro || seccionCoincide || tokens.every((t) => e.texto.includes(t))
          );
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
      if (barraProgreso) {
        const max = document.documentElement.scrollHeight - window.innerHeight;
        const p = max > 0 ? Math.min(1, Math.max(0, window.scrollY / max)) : 0;
        barraProgreso.style.transform = "scaleX(" + p.toFixed(4) + ")";
      }
      if (btnArriba) btnArriba.classList.toggle("visible", window.scrollY > 640);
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

  /* ---------------- Entrada de secciones ---------------- */
  function initReveal() {
    if (reduceMotion || !("IntersectionObserver" in window)) return;
    html.classList.add("revelar");
    const io = new IntersectionObserver((entries) => {
      entries.forEach((en) => {
        if (en.isIntersecting) {
          en.target.classList.add("en-vista");
          io.unobserve(en.target);
        }
      });
    }, { rootMargin: "0px 0px -5% 0px", threshold: 0.02 });
    secciones.forEach((s) => io.observe(s));
    /* red de seguridad: lo que ya está en pantalla se muestra igualmente */
    window.setTimeout(() => {
      secciones.forEach((s) => {
        const r = s.getBoundingClientRect();
        if (r.top < window.innerHeight && r.bottom > 0) s.classList.add("en-vista");
      });
    }, 1400);
  }

  /* ---------------- Portada: paralaje suave (solo puntero fino) ---------------- */
  function initParalaje() {
    const heroFotos = document.querySelector(".hero-fotos");
    if (!heroFotos || reduceMotion) return;
    if (window.matchMedia && !window.matchMedia("(hover: hover) and (pointer: fine)").matches) return;
    const hero = heroFotos.closest(".hero") || heroFotos;
    let raf = 0;
    let tx = 0, ty = 0;
    hero.addEventListener("pointermove", (e) => {
      const r = hero.getBoundingClientRect();
      if (!r.width || !r.height) return;
      tx = ((e.clientX - r.left) / r.width - 0.5) * 2;
      ty = ((e.clientY - r.top) / r.height - 0.5) * 2;
      if (raf) return;
      raf = window.requestAnimationFrame(() => {
        raf = 0;
        heroFotos.style.setProperty("--px", (tx * -7).toFixed(2));
        heroFotos.style.setProperty("--py", (ty * -6).toFixed(2));
      });
    });
    hero.addEventListener("pointerleave", () => {
      heroFotos.style.setProperty("--px", "0");
      heroFotos.style.setProperty("--py", "0");
    });
  }

  if (btnArriba) {
    btnArriba.addEventListener("click", () => {
      window.scrollTo({ top: 0, behavior: reduceMotion ? "auto" : "smooth" });
    });
  }

  /* ---------------- Carta viva: cambios guardados desde /admin ---------------- */
  const FOOD_DOC_URL =
    "https://firestore.googleapis.com/v1/projects/cartacapriccio/databases/(default)/documents/comida/carta" +
    "?key=AIzaSyAZBCzv7np7uFaleRwajjA3oQ5zNO6KKFo";

  function decodificarValor(v) {
    if (!v || typeof v !== "object") return null;
    if ("stringValue" in v) return v.stringValue;
    if ("integerValue" in v) return Number(v.integerValue);
    if ("doubleValue" in v) return Number(v.doubleValue);
    if ("booleanValue" in v) return Boolean(v.booleanValue);
    if ("nullValue" in v) return null;
    if ("arrayValue" in v) {
      const vals = (v.arrayValue && v.arrayValue.values) || [];
      return vals.map(decodificarValor);
    }
    if ("mapValue" in v) {
      const salida = {};
      const campos = (v.mapValue && v.mapValue.fields) || {};
      Object.keys(campos).forEach((k) => { salida[k] = decodificarValor(campos[k]); });
      return salida;
    }
    return null;
  }

  function dineroHtml(valor, extra) {
    const n = Number(valor);
    if (valor == null || !Number.isFinite(n)) return '<span class="monto vacio">—</span>';
    const cents = Math.round(n * 100);
    const entero = Math.floor(cents / 100);
    const dec = String(cents % 100).padStart(2, "0");
    const cur = extra ? "+ S/" : "S/";
    return '<span class="monto"><span class="cur">' + cur + '</span>' +
      '<span class="ent">' + entero + '</span><span class="dec">.' + dec + "</span></span>";
  }

  function actualizarMonto(celda, valor, extra) {
    if (!celda) return;
    const n = valor == null || valor === "" ? null : Number(valor);
    const vacio = n == null || !Number.isFinite(n);
    celda.classList.toggle("vacio", vacio);
    const monto = celda.querySelector(".monto");
    if (monto) {
      monto.outerHTML = dineroHtml(vacio ? null : n, extra);
    } else {
      celda.insertAdjacentHTML("beforeend", dineroHtml(vacio ? null : n, extra));
    }
  }

  function crearPlatoNuevo(ov, seccion) {
    const lista = seccion.querySelector(".lista");
    if (!lista) return null;
    const cabeceras = Array.from(seccion.querySelectorAll(".cols-cab span")).map((s) => {
      const nodo = Array.from(s.childNodes).find((c) => c.nodeType === 3 && c.nodeValue.trim());
      return nodo ? nodo.nodeValue.trim() : s.textContent.trim();
    });
    const nslots = cabeceras.length || 1;
    const precios = Array.isArray(ov.p) ? ov.p : [null];
    const celdas = [];
    for (let i = 0; i < nslots; i += 1) {
      const bruto = precios[i];
      const valor = bruto == null || bruto === "" ? null : Number(bruto);
      const ok = valor != null && Number.isFinite(valor);
      const et = cabeceras[i] ? '<span class="et">' + escaparHtml(cabeceras[i]) + "</span>" : "";
      celdas.push(
        '<div class="precio' + (ok ? "" : " vacio") + '">' + et +
        dineroHtml(ok ? valor : null, false) + "</div>"
      );
    }
    const nombre = typeof ov.n === "string" && ov.n.trim() ? ov.n.trim() : "Nuevo plato";
    const tagTxt = ov.tag == null ? "" : String(ov.tag).trim();
    const descTxt = ov.d == null ? "" : String(ov.d).trim();
    const tag = tagTxt ? '<span class="tag">' + escaparHtml(tagTxt) + "</span>" : "";
    const desc = descTxt ? '<p class="desc">' + escaparHtml(descTxt) + "</p>" : "";
    const art = document.createElement("article");
    art.className = "plato plato-nuevo";
    if (ov.id) art.dataset.item = ov.id;
    art.innerHTML =
      '<div class="plato-txt"><div class="fila-nom"><h3>' + escaparHtml(nombre) + tag +
      '</h3><span class="guia" aria-hidden="true"></span></div>' + desc + "</div>" +
      '<div class="precios">' + celdas.join("") + "</div>";
    lista.appendChild(art);
    return art;
  }

  function aplicarOverridePlato(el, ov) {
    if (!el || !ov) return;
    const esExtra = el.classList.contains("extra");
    const h3 = el.querySelector(".fila-nom h3");

    if (h3) {
      if (typeof ov.n === "string" && ov.n.trim()) {
        let nodo = Array.from(h3.childNodes).find((n) => n.nodeType === 3 && n.nodeValue.trim());
        if (!nodo) {
          nodo = document.createTextNode("");
          h3.insertBefore(nodo, h3.firstChild);
        }
        nodo.nodeValue = ov.n.trim();
      }
      if (typeof ov.tag === "string") {
        const txt = ov.tag.trim();
        let tag = h3.querySelector(".tag");
        if (txt) {
          if (!tag) {
            tag = document.createElement("span");
            tag.className = "tag";
            h3.appendChild(tag);
          }
          tag.textContent = txt;
        } else if (tag) {
          tag.remove();
        }
      }
    }

    if (typeof ov.d === "string") {
      const txt = ov.d.trim();
      const caja = el.querySelector(".plato-txt");
      let desc = el.querySelector(".plato-txt .desc");
      if (txt) {
        if (!desc && caja) {
          desc = document.createElement("p");
          desc.className = "desc";
          const fila = caja.querySelector(".fila-nom");
          if (fila) fila.insertAdjacentElement("afterend", desc);
          else caja.appendChild(desc);
        }
        if (desc) desc.textContent = txt;
      } else if (desc) {
        desc.remove();
      }
    }

    if (ov.visible === false) el.classList.add("retirado");
    else if (ov.visible === true) el.classList.remove("retirado");

    if (Array.isArray(ov.medidas)) {
      const celdas = el.querySelectorAll(".precios.medidas .precio");
      ov.medidas.forEach((m, i) => {
        if (!celdas[i]) return;
        actualizarMonto(celdas[i], Array.isArray(m) ? m[1] : null, esExtra);
      });
    } else if (Array.isArray(ov.p)) {
      const celdas = el.querySelectorAll(".precios .precio");
      ov.p.forEach((valor, i) => {
        if (celdas[i]) actualizarMonto(celdas[i], valor, esExtra);
      });
    }
  }

  function actualizarCuentas() {
    let total = 0;
    secciones.forEach((sec) => {
      const cuenta = sec.querySelectorAll(".plato:not(.retirado)").length;
      const id = sec.id.replace(/^s-/, "");
      if (id !== "llevar") total += cuenta;
      document.querySelectorAll('.rail nav a[href="#' + sec.id + '"] .cuenta').forEach((el) => {
        el.textContent = String(cuenta);
      });
      document.querySelectorAll('a[data-nav][href="#' + sec.id + '"]').forEach((a) => {
        a.classList.toggle("fuera", cuenta === 0);
      });
    });
    document.querySelectorAll(".rail-pie strong").forEach((el) => {
      el.textContent = total + " platos y bebidas";
    });
    const heroTotal = document.querySelector(".hero-datos li:first-child b");
    if (heroTotal) heroTotal.textContent = String(total);
  }

  function aplicarCambiosCarta(items) {
    if (!items || typeof items !== "object") return;
    const ids = Object.keys(items);
    if (!ids.length) return;

    const porId = new Map();
    document.querySelectorAll("[data-item]").forEach((el) => {
      if (el.dataset.item) porId.set(el.dataset.item, el);
    });

    ids.forEach((id) => {
      const ov = items[id];
      if (!ov || typeof ov !== "object") return;
      if (ov.custom) {
        const sec = document.getElementById("s-" + String(ov.cat || ""));
        if (!sec) return;
        const existente = porId.get(id) || sec.querySelector('.plato-nuevo[data-item="' + id.replace(/"/g, "") + '"]');
        const art = existente || crearPlatoNuevo(Object.assign({ id: id }, ov), sec);
        if (!art) return;
        if (existente) aplicarOverridePlato(art, ov);
        if (ov.visible === false) art.classList.add("retirado");
        porId.set(id, art);
        return;
      }
      const el = porId.get(id);
      if (el) aplicarOverridePlato(el, ov);
    });

    construirIndice();
    actualizarCuentas();
    aplicarFiltro(input ? input.value : "");
  }

  function initCartaViva() {
    if (!("fetch" in window)) return;
    window.fetch(FOOD_DOC_URL, { cache: "no-store" })
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (!data || !data.fields || !data.fields.items) return;
        const items = decodificarValor(data.fields.items);
        if (items && typeof items === "object") aplicarCambiosCarta(items);
      })
      .catch(() => { /* la carta base ya está visible */ });
  }

  /* ---------------- Arranque ---------------- */
  construirIndice();
  initReveal();
  initParalaje();
  onScroll();
  initCartaViva();
})();
