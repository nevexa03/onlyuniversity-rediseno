/* Only University · rediseño. Sin dependencias. */
(function () {
  'use strict';
  var d = document, w = window, root = d.documentElement;
  root.classList.add('js');
  var quieto = w.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (s, c) { return (c || d).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || d).querySelectorAll(s)); };

  /* ---------- cabecera: sólida y compacta al hacer scroll */
  var hdr = $('#hdr');
  function onScroll() {
    var y = w.scrollY;
    hdr.classList.toggle('is-solid', y > 40);
    hdr.classList.toggle('is-mini', y > 160);
  }
  onScroll();
  w.addEventListener('scroll', onScroll, { passive: true });

  /* ---------- menú */
  var burger = $('.burger'), nav = $('#nav');
  function cerrarMenu() {
    nav.classList.remove('is-open'); burger.setAttribute('aria-expanded', 'false');
    burger.setAttribute('aria-label', 'Abrir menú'); d.body.classList.remove('menu-abierto');
  }
  burger.addEventListener('click', function () {
    var abrir = !nav.classList.contains('is-open');
    nav.classList.toggle('is-open', abrir); burger.setAttribute('aria-expanded', String(abrir));
    burger.setAttribute('aria-label', abrir ? 'Cerrar menú' : 'Abrir menú'); d.body.classList.toggle('menu-abierto', abrir);
  });
  var items = $$('.nav__item');
  function cerrarSubs(salvo) {
    items.forEach(function (it) {
      if (it === salvo) return;
      it.classList.remove('is-open');
      var b = $('.nav__btn', it); if (b) b.setAttribute('aria-expanded', 'false');
    });
  }
  items.forEach(function (it) {
    var b = $('.nav__btn', it); if (!b) return;
    b.addEventListener('click', function () {
      var abrir = !it.classList.contains('is-open');
      cerrarSubs(it); it.classList.toggle('is-open', abrir); b.setAttribute('aria-expanded', String(abrir));
    });
    var hover = w.matchMedia('(hover: hover) and (min-width: 1021px)');
    it.addEventListener('mouseenter', function () { if (hover.matches) { cerrarSubs(it); it.classList.add('is-open'); b.setAttribute('aria-expanded', 'true'); } });
    it.addEventListener('mouseleave', function () { if (hover.matches) { it.classList.remove('is-open'); b.setAttribute('aria-expanded', 'false'); } });
  });
  d.addEventListener('click', function (e) { if (!e.target.closest('.nav__item')) cerrarSubs(); });
  d.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    var abierto = $('.nav__item.is-open');
    if (abierto) { cerrarSubs(); $('.nav__btn', abierto).focus(); }
    else if (nav.classList.contains('is-open')) { cerrarMenu(); burger.focus(); }
  });
  $$('#nav a').forEach(function (a) { a.addEventListener('click', cerrarMenu); });

  /* ---------- vídeo de portada: se carga después de la página */
  var video = $('.hero__media video'), pausa = $('.hero__pausa');
  if (video && !quieto && !(navigator.connection && navigator.connection.saveData)) {
    w.addEventListener('load', function () {
      setTimeout(function () {
        var movil = w.matchMedia('(max-width: 700px)').matches;
        video.src = movil ? video.dataset.srcMovil : video.dataset.src;
        video.addEventListener('playing', function () { video.classList.add('is-on'); pausa.hidden = false; }, { once: true });
        var p = video.play(); if (p && p.catch) p.catch(function () {});
      }, 400);
    });
    pausa.addEventListener('click', function () {
      if (video.paused) { video.play(); pausa.classList.remove('is-paused'); pausa.setAttribute('aria-label', 'Pausar el vídeo'); }
      else { video.pause(); pausa.classList.add('is-paused'); pausa.setAttribute('aria-label', 'Reproducir el vídeo'); }
    });
  }

  /* ---------- filtro de destinos */
  $$('.chips').forEach(function (grupo) {
    var lista = $(grupo.dataset.filtra); if (!lista) return;
    grupo.addEventListener('click', function (e) {
      var b = e.target.closest('.chip'); if (!b) return;
      var r = b.dataset.region;
      $$('.chip', grupo).forEach(function (c) { c.setAttribute('aria-pressed', String(c === b)); });
      $$('.dcard', lista).forEach(function (c) { c.hidden = r !== 'todos' && c.dataset.region.split(' ').indexOf(r) < 0; });
      lista.classList.toggle('is-filtrado', r !== 'todos');
    });
  });

  /* ---------- carriles con flechas */
  $$('[data-rail]').forEach(function (rail) {
    var t = $('.rail__track', rail), bs = $$('.rail__btn', rail);
    function estado() {
      bs[0].disabled = t.scrollLeft < 8;
      bs[1].disabled = t.scrollLeft + t.clientWidth > t.scrollWidth - 8;
    }
    bs.forEach(function (b) {
      b.addEventListener('click', function () {
        t.scrollBy({ left: Number(b.dataset.dir) * Math.max(t.clientWidth * 0.8, 280), behavior: quieto ? 'auto' : 'smooth' });
      });
    });
    t.addEventListener('scroll', estado, { passive: true }); w.addEventListener('resize', estado); estado();
  });

  /* ---------- opiniones como historias: caras, barras de progreso y avance automático */
  $$('.reviews').forEach(function (sec) {
    var rail = $('[data-rail]', sec), track = rail && $('.rail__track', rail), cards = $$('.review', sec);
    if (!track || cards.length < 2 || !('IntersectionObserver' in w)) return;
    var N = cards.length, i = 0, t = 0, dur = 8000, sonando = !quieto, visible = false, encima = false, ultimo = 0, raf = 0;
    var el = function (tag, cls, txt) { var e = d.createElement(tag); if (cls) e.className = cls; if (txt) e.textContent = txt; return e; };
    sec.classList.add('reviews--historias');
    track.removeAttribute('tabindex');
    /* caras */
    var caras = el('div', 'historias__caras');
    caras.setAttribute('role', 'group'); caras.setAttribute('aria-label', 'Elige una opinión');
    var botones = cards.map(function (c, k) {
      var nombre = $('.review__name', c).textContent, b = el('button', 'historias__cara');
      b.type = 'button';
      var av = $('.avatar', c), cara = el('span', 'avatar historias__ini');
      cara.style.background = av.style.background; cara.setAttribute('data-ini', av.textContent.trim()); cara.setAttribute('aria-hidden', 'true');
      var aro = el('span', 'historias__aro'); aro.appendChild(cara);
      b.appendChild(aro); b.appendChild(el('span', 'oculto', 'Opinión de '));
      b.appendChild(el('span', 'historias__nombre', nombre.split(' ')[0]));
      b.addEventListener('click', function () { ir(k); });
      caras.appendChild(b);
      return b;
    });
    /* barras */
    var barras = el('div', 'historias__barras'); barras.setAttribute('aria-hidden', 'true');
    var rellenos = cards.map(function () { var s = el('span'), f = el('i'); s.appendChild(f); barras.appendChild(s); return f; });
    track.insertBefore(barras, track.firstChild);
    /* controles */
    var ctrl = el('div', 'historias__ctrl');
    var bAnt = el('button', 'rail__btn'), bPausa = el('button', 'rail__btn historias__pausa'), bSig = el('button', 'rail__btn'), cuenta = el('span', 'historias__cuenta');
    bAnt.type = bPausa.type = bSig.type = 'button';
    bAnt.setAttribute('aria-label', 'Opinión anterior'); bSig.setAttribute('aria-label', 'Opinión siguiente');
    bAnt.innerHTML = '<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="m15 18-6-6 6-6"/></svg>';
    bSig.innerHTML = '<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="m9 18 6-6-6-6"/></svg>';
    bPausa.innerHTML = '<svg class="i i-pausa" viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5v14M15 5v14"/></svg><svg class="i i-play" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l10.5-6.5z"/></svg>';
    ctrl.appendChild(bAnt); ctrl.appendChild(bPausa); ctrl.appendChild(bSig); ctrl.appendChild(cuenta);
    rail.appendChild(ctrl);
    var head = $('.reviews__head', sec); head.parentNode.insertBefore(caras, head.nextSibling);
    var pintarPausa = function () {
      bPausa.setAttribute('aria-label', sonando ? 'Pausar las opiniones' : 'Reproducir las opiniones');
      sec.classList.toggle('is-pausa', !sonando);
    };
    var ir = function (n) {
      i = (n + N) % N; t = 0;
      dur = 6000 + $('.review__text', cards[i]).textContent.length * 12;
      cards.forEach(function (c, k) {
        var on = k === i;
        c.classList.toggle('is-actual', on);
        c.setAttribute('aria-hidden', String(!on));
        if ('inert' in c) c.inert = !on;
        rellenos[k].style.transform = 'scaleX(' + (k < i ? 1 : 0) + ')';
        botones[k].setAttribute('aria-current', on ? 'true' : 'false');
        if (on) botones[k].classList.add('is-vista');
      });
      cuenta.textContent = (i + 1) + ' / ' + N;
      var cb = botones[i];
      if (caras.scrollWidth > caras.clientWidth) caras.scrollTo({ left: cb.offsetLeft - caras.clientWidth / 2 + cb.offsetWidth / 2, behavior: quieto ? 'auto' : 'smooth' });
    };
    var avanza = function () { return sonando && visible && !encima && !d.hidden && !track.contains(d.activeElement); };
    var bucle = function (ts) {
      var dt = ultimo ? Math.min(100, ts - ultimo) : 0; ultimo = ts;
      if (avanza()) {
        t += dt;
        rellenos[i].style.transform = 'scaleX(' + Math.min(1, t / dur) + ')';
        if (t >= dur) ir(i + 1);
      }
      raf = visible ? requestAnimationFrame(bucle) : 0;
    };
    var medir = function () {
      track.style.minHeight = '';
      var alto = 0;
      cards.forEach(function (c) { alto = Math.max(alto, c.offsetHeight); });
      track.style.minHeight = alto + 'px';
    };
    bAnt.addEventListener('click', function () { ir(i - 1); });
    bSig.addEventListener('click', function () { ir(i + 1); });
    bPausa.addEventListener('click', function () { sonando = !sonando; pintarPausa(); });
    track.addEventListener('mouseenter', function () { encima = true; });
    track.addEventListener('mouseleave', function () { encima = false; });
    var x0 = null;
    track.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
    track.addEventListener('touchend', function (e) {
      if (x0 === null) return;
      var dx = e.changedTouches[0].clientX - x0; x0 = null;
      if (Math.abs(dx) > 50) ir(i + (dx < 0 ? 1 : -1));
    });
    new IntersectionObserver(function (es) {
      visible = es[0].isIntersecting;
      if (visible && !raf) { ultimo = 0; raf = requestAnimationFrame(bucle); }
    }, { threshold: .15 }).observe(track);
    ir(0); pintarPausa(); medir();
    w.addEventListener('load', medir);
    var rzH; w.addEventListener('resize', function () { clearTimeout(rzH); rzH = setTimeout(medir, 150); });
  });

  /* ---------- leer más (reseñas y excursiones) */
  d.addEventListener('click', function (e) {
    var b = e.target.closest('.review__more, .exc__mas'); if (!b) return;
    var card = b.closest('.review, .exc'), abierto = card.classList.toggle('is-open');
    b.setAttribute('aria-expanded', String(abierto));
    b.textContent = abierto ? 'Leer menos' : (b.classList.contains('exc__mas') ? 'Leer más' : 'Leer entera');
  });
  function sobra() {
    $$('.review__text, .exc__txt p').forEach(function (p) {
      var card = p.closest('.review, .exc'); if (card.classList.contains('is-open')) return;
      var b = $('.review__more, .exc__mas', card);
      if (b) b.hidden = p.scrollHeight <= p.clientHeight + 2;
    });
  }
  w.addEventListener('load', sobra); w.addEventListener('resize', sobra);

  /* ---------- galería + foto ampliada */
  var gal = $('[data-gal]'), lb = $('#lb');
  var mas = $('.gal__mas');
  if (mas) mas.addEventListener('click', function () { gal.classList.add('is-todas'); mas.parentNode.remove(); var f = $('.gal__extra button', gal); if (f) f.focus(); });
  var lbLista = [], lbI = 0, lbVuelta = null, lbVer = null, lbAbrir = null;
  if (lb && lb.showModal) {
    var lbImg = $('.lb__img', lb), cuenta = $('.lb__count', lb);
    lbVer = function (n) {
      lbI = (n + lbLista.length) % lbLista.length;
      lbImg.src = lbLista[lbI].src; lbImg.alt = lbLista[lbI].alt;
      cuenta.textContent = (lbI + 1) + ' / ' + lbLista.length;
    };
    lbAbrir = function (lista, n, vuelta) { lbLista = lista; lbVuelta = vuelta; lbVer(n); lb.showModal(); };
    $('.lb__close', lb).addEventListener('click', function () { lb.close(); });
    $('.lb__prev', lb).addEventListener('click', function () { lbVer(lbI - 1); });
    $('.lb__next', lb).addEventListener('click', function () { lbVer(lbI + 1); });
    lb.addEventListener('click', function (e) { if (e.target === lb) lb.close(); });
    lb.addEventListener('keydown', function (e) { if (e.key === 'ArrowLeft') lbVer(lbI - 1); if (e.key === 'ArrowRight') lbVer(lbI + 1); });
    lb.addEventListener('close', function () { if (lbVuelta) lbVuelta.focus(); });
    var x0 = null;
    lb.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
    lb.addEventListener('touchend', function (e) { if (x0 === null) return; var dx = e.changedTouches[0].clientX - x0; if (Math.abs(dx) > 50) lbVer(lbI + (dx < 0 ? 1 : -1)); x0 = null; });
  }
  var listaDe = function (botones) { return botones.map(function (b) { return { src: b.dataset.full, alt: $('img', b).alt }; }); };
  if (gal && lbAbrir) {
    var fotos = $$('button', gal), listaGal = listaDe(fotos);
    fotos.forEach(function (b, n) { b.addEventListener('click', function () { gal.classList.add('is-todas'); lbAbrir(listaGal, n, b); }); });
  }

  /* ---------- mesa de polaroids: arrastrar, barajar y ver en grande (mazo deslizable en móvil) */
  var mesa = $('[data-mesa]');
  if (mesa && 'IntersectionObserver' in w) {
    var mUl = $('.mesa__fotos', mesa), mPolas = $$('.mpola', mesa), mBtns = mPolas.map(function (p) { return $('button', p); }),
        mBarajar = $('.mesa__barajar', mesa), mLista = listaDe(mBtns);
    var modo = '', zTop = 20, orden = mPolas.map(function (p, i) { return i; }), mW = 0, mH = 0, pw = 0, ph = 0;
    var azar = function (a, b) { return a + Math.random() * (b - a); };
    var lim = function (v, a, b) { return Math.max(a, Math.min(b, v)); };
    var poner = function (p, x, y, r, s) {
      p.style.setProperty('--x', x + 'px'); p.style.setProperty('--y', y + 'px');
      p.style.setProperty('--r', r + 'deg'); p.style.setProperty('--s', s);
      p._x = x; p._y = y;
    };
    var mezclar = function (a) {
      for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), t = a[i]; a[i] = a[j]; a[j] = t; }
      return a;
    };
    var medirMesa = function () { mW = mUl.clientWidth; mH = mUl.clientHeight; pw = mPolas[0].offsetWidth; ph = mPolas[0].offsetHeight; };
    /* ordenador: fotos esparcidas en una rejilla con desorden */
    var esparcir = function () {
      medirMesa();
      var cols = mW > 900 ? 4 : 3, filas = Math.ceil(mPolas.length / cols), huecos = mezclar(mPolas.map(function (p, i) { return i; }));
      mPolas.forEach(function (p, k) {
        var h = huecos[k], c = h % cols, f = Math.floor(h / cols);
        var x = (mW - pw) * (cols > 1 ? c / (cols - 1) : .5) + azar(-30, 30);
        var y = (mH - ph) * (filas > 1 ? f / (filas - 1) : .5) + azar(-18, 18);
        poner(p, lim(x, -10, mW - pw + 10), lim(y, -10, mH - ph + 10), azar(-11, 11), 1);
        p.style.zIndex = 10 + k; p.style.visibility = '';
      });
    };
    /* móvil: mazo de fotos, la última de "orden" queda arriba */
    var arriba = function () { return mPolas[orden[orden.length - 1]]; };
    var apilar = function () {
      medirMesa();
      var n = orden.length;
      orden.forEach(function (idx, pos) {
        var p = mPolas[idx], fondo = n - 1 - pos, vis = Math.min(fondo, 3);
        poner(p, (mW - pw) / 2 + (fondo ? (idx % 2 ? 9 : -9) : 0), 8 + vis * 10, fondo ? (idx % 2 ? 5 : -5) : -1.5, 1 - vis * .045);
        p.style.zIndex = 100 - fondo;
        p.style.visibility = fondo > 3 ? 'hidden' : '';
        mBtns[idx].tabIndex = fondo ? -1 : 0;
      });
    };
    var colocar = function () {
      var nuevo = w.innerWidth <= 700 ? 'mazo' : 'mesa';
      mesa.classList.toggle('mesa--mazo', nuevo === 'mazo');
      if (nuevo === 'mazo') {
        mUl.style.height = '';
        mUl.style.height = (mPolas[0].offsetHeight + 50) + 'px';
        apilar();
      } else {
        mUl.style.height = '';
        mBtns.forEach(function (b) { b.tabIndex = 0; });
        esparcir();
      }
      modo = nuevo;
    };
    var lanzar = function (p, dir) {
      if (p._lanzando) return;
      p._lanzando = true;
      poner(p, p._x + dir * mW, p._y - 30, dir * 28, 1);
      p.classList.add('is-lanzada');
      setTimeout(function () {
        var idx = mPolas.indexOf(p);
        orden.splice(orden.indexOf(idx), 1); orden.unshift(idx);
        p.classList.add('is-sin-trans'); p.classList.remove('is-lanzada');
        apilar();
        void p.offsetWidth;
        p.classList.remove('is-sin-trans');
        p._lanzando = false;
      }, quieto ? 0 : 380);
    };
    mPolas.forEach(function (p, idx) {
      var b = mBtns[idx], activo = false, movido = false, sx = 0, sy = 0, ox = 0, oy = 0, pid = null;
      p.addEventListener('pointerdown', function (e) {
        if (e.button) return;
        activo = true; movido = false; p._arrastrado = false;
        sx = e.clientX; sy = e.clientY; ox = p._x || 0; oy = p._y || 0; pid = e.pointerId;
        if (modo === 'mesa') p.style.zIndex = ++zTop;
      });
      p.addEventListener('pointermove', function (e) {
        if (!activo) return;
        var dx = e.clientX - sx, dy = e.clientY - sy;
        if (!movido) {
          if (Math.abs(dx) + Math.abs(dy) < 7) return;
          if (modo === 'mazo' && (p !== arriba() || Math.abs(dy) > Math.abs(dx))) { activo = false; return; }
          movido = true;
          try { p.setPointerCapture(pid); } catch (er) {}
          p.classList.add('is-arrastre');
        }
        if (modo === 'mesa') {
          poner(p, lim(ox + dx, -40, mW - pw + 40), lim(oy + dy, -60, mH - ph + 60), parseFloat(p.style.getPropertyValue('--r')) || 0, 1);
        } else {
          poner(p, ox + dx, oy, dx / 14, 1);
        }
      });
      var soltar = function (e, cancelado) {
        if (!activo) return;
        activo = false;
        p.classList.remove('is-arrastre');
        if (!movido) return;
        p._arrastrado = true;
        if (modo === 'mazo') {
          var dx = e.clientX - sx;
          if (!cancelado && Math.abs(dx) > 80) lanzar(p, dx > 0 ? 1 : -1); else apilar();
        }
      };
      p.addEventListener('pointerup', function (e) { soltar(e, false); });
      p.addEventListener('pointercancel', function (e) { soltar(e, true); });
      b.addEventListener('click', function () {
        if (p._arrastrado) { p._arrastrado = false; return; }
        if (lbAbrir) lbAbrir(mLista, idx, b);
      });
    });
    mBarajar.addEventListener('click', function () { if (modo === 'mazo') lanzar(arriba(), -1); });
    mesa.classList.add('mesa--activa');
    colocar();
    if (quieto) mesa.classList.add('is-vista', 'is-asentada');
    else {
      var ioM = new IntersectionObserver(function (es) {
        if (!es[0].isIntersecting) return;
        ioM.disconnect();
        mesa.classList.add('is-vista');
        setTimeout(function () { mesa.classList.add('is-asentada'); }, mPolas.length * 110 + 900);
      }, { threshold: .3 });
      ioM.observe(mUl);
    }
    var rzM, anchoM = w.innerWidth;
    w.addEventListener('resize', function () {
      clearTimeout(rzM);
      rzM = setTimeout(function () { if (w.innerWidth !== anchoM) { anchoM = w.innerWidth; colocar(); } }, 150);
    });
  }

  /* ---------- submenú de la ficha: marca la sección visible */
  var sub = $('.subnav');
  if (sub && 'IntersectionObserver' in w) {
    var enlaces = $$('a', sub), secs = enlaces.map(function (a) { return $(a.getAttribute('href')); });
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        enlaces.forEach(function (a) {
          var on = a.getAttribute('href') === '#' + e.target.id;
          a.classList.toggle('is-here', on);
          if (on) {
            /* solo desplaza la barra del submenú en horizontal, nunca la página */
            var c = a.parentNode, l = a.offsetLeft - c.offsetLeft, r = l + a.offsetWidth;
            if (l < c.scrollLeft) c.scrollLeft = l - 16;
            else if (r > c.scrollLeft + c.clientWidth) c.scrollLeft = r - c.clientWidth + 16;
          }
        });
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    secs.forEach(function (s) { if (s) io.observe(s); });
  }

  /* ---------- barra de reserva en móvil (fichas) */
  var barra = $('.reserva-movil'), dhero = $('.dhero');
  if (barra && dhero && 'IntersectionObserver' in w) {
    new IntersectionObserver(function (es) { barra.classList.toggle('is-on', !es[0].isIntersecting); }).observe(dhero);
  }

  /* ---------- vuelo de ventajas: el avión recorre la ruta y desbloquea cada parada */
  var vuelo = $('.vuelo');
  if (vuelo && !quieto && 'requestAnimationFrame' in w) {
    var NS = 'http://www.w3.org/2000/svg';
    var ruta = $('.vuelo__ruta', vuelo), base = $('.vuelo__base', vuelo), hecho = $('.vuelo__hecho', vuelo),
        gPuntos = $('.vuelo__puntos', vuelo), avion = $('.vuelo__avion', vuelo), paradas = $$('.vparada', vuelo),
        cont = $('.vuelo__cont'), contN = cont && $('b', cont), salida = $('.vuelo__salida', vuelo), meta = $('.vuelo__mundo', vuelo);
    var largo = 0, marcas = [], puntos = [], actual = 0, objetivo = 0, abiertas = 0, anim = 0;
    var medir = function () {
      var r = vuelo.getBoundingClientRect(), foco = w.innerHeight * .62;
      objetivo = Math.max(0, Math.min(largo, (foco - r.top) / r.height * largo * 1.04));
    };
    var pintar = function () {
      var p = base.getPointAtLength(actual), q = base.getPointAtLength(Math.min(largo, actual + 2)), b = base.getPointAtLength(Math.max(0, actual - 2));
      var ang = Math.atan2(q.y - b.y, q.x - b.x) * 180 / Math.PI + 90;
      avion.style.transform = 'translate(' + p.x + 'px,' + p.y + 'px) rotate(' + ang + 'deg)';
      hecho.style.strokeDashoffset = largo - actual;
      paradas.forEach(function (li, i) {
        if (!li.classList.contains('is-on') && actual >= marcas[i] - 2) {
          li.classList.add('is-on');
          if (puntos[i]) puntos[i].classList.add('is-on');
          abiertas++;
          if (contN) contN.textContent = abiertas;
          if (cont && abiertas === paradas.length) {
            cont.classList.add('is-todas');
            cont.textContent = '¡Las ' + abiertas + ' ventajas desbloqueadas!';
          }
        }
      });
      vuelo.classList.toggle('is-llegada', actual >= largo - 4);
    };
    var trazar = function () {
      var r = vuelo.getBoundingClientRect(), movil = w.innerWidth <= 900, pts = [];
      ruta.setAttribute('viewBox', '0 0 ' + r.width + ' ' + r.height);
      var cx = movil ? 26 : r.width / 2, amp = movil ? 10 : Math.min(70, r.width * .07);
      var s0 = salida.getBoundingClientRect();
      pts.push([cx, s0.bottom - r.top + 34]);
      paradas.forEach(function (li, i) {
        var c = $('.vparada__card', li).getBoundingClientRect();
        pts.push([cx + (i % 2 ? amp : -amp), c.top - r.top + c.height / 2]);
      });
      var m = meta.getBoundingClientRect();
      pts.push([cx, m.top - r.top + m.height / 2]);
      /* curva suave (Catmull-Rom a Bézier) */
      var d = 'M' + pts[0][0] + ' ' + pts[0][1];
      for (var i = 0; i < pts.length - 1; i++) {
        var p0 = pts[i - 1] || pts[i], p1 = pts[i], p2 = pts[i + 1], p3 = pts[i + 2] || p2;
        d += ' C' + (p1[0] + (p2[0] - p0[0]) / 6) + ' ' + (p1[1] + (p2[1] - p0[1]) / 6) + ' ' +
             (p2[0] - (p3[0] - p1[0]) / 6) + ' ' + (p2[1] - (p3[1] - p1[1]) / 6) + ' ' + p2[0] + ' ' + p2[1];
      }
      base.setAttribute('d', d);
      hecho.setAttribute('d', d);
      largo = base.getTotalLength();
      hecho.style.strokeDasharray = largo;
      /* longitud de la ruta al llegar a cada parada */
      marcas = [];
      var k = 1;
      for (var l = 0; l <= largo && k < pts.length; l += 4) {
        if (base.getPointAtLength(l).y >= pts[k][1] - 1) { marcas.push(l); k++; }
      }
      while (marcas.length < pts.length - 1) marcas.push(largo);
      while (gPuntos.firstChild) gPuntos.removeChild(gPuntos.firstChild);
      puntos = pts.slice(1, -1).map(function (p, i) {
        var c = document.createElementNS(NS, 'circle');
        c.setAttribute('cx', p[0]); c.setAttribute('cy', p[1]); c.setAttribute('r', 8);
        if (paradas[i].classList.contains('is-on')) c.classList.add('is-on');
        gPuntos.appendChild(c);
        return c;
      });
      medir(); actual = objetivo; pintar();
    };
    var bucle = function () {
      var dif = objetivo - actual;
      actual += Math.abs(dif) < .5 ? dif : dif * .12;
      pintar();
      anim = Math.abs(objetivo - actual) > .5 ? requestAnimationFrame(bucle) : 0;
    };
    var alMover = function () { medir(); if (!anim) anim = requestAnimationFrame(bucle); };
    vuelo.classList.add('vuelo--activo');
    var arrancar = function () { trazar(); w.addEventListener('scroll', alMover, { passive: true }); };
    if (document.readyState === 'complete') arrancar(); else w.addEventListener('load', arrancar);
    var rz;
    w.addEventListener('resize', function () { clearTimeout(rz); rz = setTimeout(trazar, 150); });
  }

  /* ---------- pasos: una maleta recorre los pasos y los va completando */
  if (!quieto && 'requestAnimationFrame' in w) $$('.pasosv').forEach(function (cont) {
    var lista = $('.pasos', cont), pasosL = $$('.paso', cont), nums = $$('.paso__n', cont),
        pista = $('.pasos__pista', cont), relleno = $('i', pista), maleta = $('.pasos__maleta', cont);
    var vertical = false, ini = [0, 0], fin = [0, 0], umbrales = [], actual = 0, objetivo = 0, anim = 0, parado = 0;
    var centro = function (el, r) {
      var b = el.getBoundingClientRect();
      return [b.left - r.left + b.width / 2, b.top - r.top + b.height / 2];
    };
    var medir = function () {
      var r = lista.getBoundingClientRect(), vh = w.innerHeight, p;
      if (vertical) p = (vh * .62 - r.top) / r.height;
      else p = (vh * .88 - r.top) / (vh * .5);
      objetivo = Math.max(0, Math.min(1, p));
    };
    var pintar = function () {
      var x = ini[0] + (fin[0] - ini[0]) * actual, y = ini[1] + (fin[1] - ini[1]) * actual;
      maleta.style.transform = 'translate(' + x + 'px,' + y + 'px)';
      relleno.style.transform = (vertical ? 'scaleY(' : 'scaleX(') + actual + ')';
      pasosL.forEach(function (li, i) {
        li.classList.toggle('is-on', actual >= Math.max(.02, umbrales[i] - .005));
      });
      cont.classList.toggle('is-lista', actual >= .995);
    };
    var colocar = function () {
      vertical = w.innerWidth <= 1100;
      cont.classList.add('is-midiendo');
      var r = cont.getBoundingClientRect();
      var cs = nums.map(function (el) { return centro(el, r); });
      cont.classList.remove('is-midiendo');
      ini = cs[0];
      var ult = cs[cs.length - 1];
      /* la maleta termina justo después del último número, sin taparlo */
      fin = vertical ? [ult[0], ult[1] + 46] : [ult[0] + 50, ult[1]];
      var eje = vertical ? 1 : 0, total = fin[eje] - ini[eje];
      umbrales = cs.map(function (c) { return (c[eje] - ini[eje]) / total; });
      if (vertical) { pista.style.cssText = 'left:' + (ini[0] - 2) + 'px;top:' + ini[1] + 'px;height:' + (fin[1] - ini[1]) + 'px'; }
      else { pista.style.cssText = 'left:' + ini[0] + 'px;top:' + (ini[1] - 2) + 'px;width:' + (fin[0] - ini[0]) + 'px'; }
      medir(); actual = objetivo; pintar();
    };
    var bucle = function () {
      var dif = objetivo - actual;
      actual += Math.abs(dif) < .002 ? dif : dif * .1;
      pintar();
      maleta.classList.add('is-rueda');
      clearTimeout(parado); parado = setTimeout(function () { maleta.classList.remove('is-rueda'); }, 160);
      anim = Math.abs(objetivo - actual) > .001 ? requestAnimationFrame(bucle) : 0;
    };
    cont.classList.add('pasosv--activo');
    var arrancar = function () {
      colocar();
      w.addEventListener('scroll', function () { medir(); if (!anim) anim = requestAnimationFrame(bucle); }, { passive: true });
    };
    if (d.readyState === 'complete') arrancar(); else w.addEventListener('load', arrancar);
    var rz; w.addEventListener('resize', function () { clearTimeout(rz); rz = setTimeout(colocar, 150); });
  });

  /* ---------- WhatsApp fijo: saluda una vez */
  var waf = $('.wa-fijo');
  if (waf && !quieto) setTimeout(function () { waf.classList.add('is-saluda'); setTimeout(function () { waf.classList.remove('is-saluda'); }, 4000); }, 6000);

  /* ---------- aparición al hacer scroll */
  if ('IntersectionObserver' in w && !quieto) {
    var rv = $$('.shead, .dcard, .ventaja, .paso, .polas, .review, .faq__q, .ibox, .exc, .datos li, .ogc, .idea, .hito, .pcard, .pago, .cifras p');
    var vio = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('is-in'); vio.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    rv.forEach(function (el) {
      var r = el.getBoundingClientRect();
      if (r.top < w.innerHeight && r.bottom > 0) return;   // lo que ya se ve no se anima
      el.classList.add('rv'); vio.observe(el);
    });
  }

  /* ---------- formulario de presupuesto */
  var form = $('#presupuesto');
  if (form) {
    var q = new URLSearchParams(location.search), sel = $('#f-destino', form);
    if (q.get('destino')) { var o = $('option[data-slug="' + q.get('destino') + '"]', sel); if (o) o.selected = true; }
    if (q.get('open') === 'si') { var si = $('input[name="open_groups"][value="Sí"]', form); if (si) si.checked = true; }
    var estado = $('.form__estado', form);
    var msgs = { nombre: 'Escribe tu nombre.', email: 'Escribe un email válido.', movil: 'Escribe un móvil de contacto válido.', destino: 'Elige un destino.', privacidad: 'Tienes que aceptar la política de privacidad.', consentimiento: 'Necesitamos tu autorización para contestarte.' };
    var validar = function (el) {
      var f = el.closest('.field'), e = $('#' + el.id + '-e');
      var ok = el.checkValidity();
      if (el.name === 'movil' && el.value) ok = /^[+\d][\d\s-]{8,}$/.test(el.value.trim());
      if (f) f.classList.toggle('is-error', !ok);
      el.setAttribute('aria-invalid', String(!ok));
      if (e) { e.textContent = ok ? '' : msgs[el.name]; if (!ok) el.setAttribute('aria-describedby', e.id); }
      return ok;
    };
    var req = $$('[required]', form);
    // los errores se quitan al corregir; al salir de un campo solo se marca si lo escrito no vale (un campo vacío se avisa al enviar)
    req.forEach(function (el) {
      var marcado = function () { return el.getAttribute('aria-invalid') === 'true'; };
      el.addEventListener(el.type === 'checkbox' || el.tagName === 'SELECT' ? 'change' : 'input', function () { if (marcado()) validar(el); });
      if (el.type !== 'checkbox' && el.tagName !== 'SELECT') el.addEventListener('blur', function () { if (el.value) validar(el); });
    });
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var malos = req.filter(function (el) { return !validar(el); });
      estado.className = 'form__estado';
      if (malos.length) { estado.textContent = 'Revisa los campos marcados.'; estado.classList.add('is-error'); malos[0].focus(); return; }
      var fin = form.dataset.endpoint;
      if (!fin) {
        estado.textContent = 'Formulario de prueba: en la maqueta no se envía. Al publicar la web llegará al correo de Only University.';
        estado.classList.add('is-ok'); return;
      }
      var btn = $('button[type=submit]', form); btn.disabled = true; estado.textContent = 'Enviando…';
      fetch(fin, { method: 'POST', body: new FormData(form), headers: { Accept: 'application/json' } })
        .then(function (r) { if (!r.ok) throw new Error(r.status); location.href = form.dataset.gracias; })
        .catch(function () {
          btn.disabled = false; estado.classList.add('is-error');
          estado.textContent = 'No se ha podido enviar. Inténtalo de nuevo o escríbenos por WhatsApp al 691 395 742.';
        });
    });
  }
})();
