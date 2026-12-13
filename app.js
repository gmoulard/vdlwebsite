// Villa des Luquettes — navigation, révélations, galerie, calendrier des disponibilités
(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];

  // ── Animation d'ouverture : un clic, une touche ou la molette la passent ──
  const root = document.documentElement, veil = $('.intro-veil');
  if (root.classList.contains('intro') && veil) {
    const skip = () => root.classList.add('intro-done');
    veil.addEventListener('click', skip);
    ['keydown', 'wheel', 'touchmove'].forEach(t => addEventListener(t, skip, { once: true, passive: true }));
    veil.addEventListener('animationend', e => { if (e.animationName === 'veil-up') skip(); });
  }

  // ── Navigation ─────────────────────────────
  const nav = $('#nav');
  const onScroll = () => nav.classList.toggle('scrolled', scrollY > 40);
  addEventListener('scroll', onScroll, { passive: true }); onScroll();

  const burger = $('.burger'), menu = $('#menu-mobile');
  const setMenu = open => { burger.setAttribute('aria-expanded', open); menu.hidden = !open; document.body.style.overflow = open ? 'hidden' : ''; nav.classList.toggle('scrolled', open || scrollY > 40); };
  burger.addEventListener('click', () => setMenu(menu.hidden));
  $$('a', menu).forEach(a => a.addEventListener('click', () => setMenu(false)));

  // ── Bouton « Réserver en direct » flottant (mobile), après le haut de page ──
  const call = $('.call-float'), heroEl = $('.hero, .page-head');
  if (call && heroEl) {
    const onCall = () => call.classList.toggle('show', scrollY > heroEl.offsetHeight * 0.8);
    addEventListener('scroll', onCall, { passive: true }); onCall();
  }

  // ── Apparitions au scroll ──────────────────
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px' });
  $$('.reveal').forEach(el => io.observe(el));

  // ── Parallaxe douce (piscine) ──────────────
  const par = $('.parallax');
  if (par && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
    const tick = () => {
      const r = par.parentElement.getBoundingClientRect();
      if (r.bottom > 0 && r.top < innerHeight) par.style.transform = `translateY(${((r.top + r.height / 2) - innerHeight / 2) * -0.12}px)`;
    };
    addEventListener('scroll', () => requestAnimationFrame(tick), { passive: true }); tick();
  }

  // ── Galerie plein écran ────────────────────
  const G = window.GALLERY || [];
  const lb = $('#lb'), lbImg = $('#lb-img'), lbCap = $('#lb-cap');
  let cur = 0;
  // Jamais plus grand que la vraie résolution de la photo (÷ 1,5 pour rester net sur écran haute définition)
  lbImg.addEventListener('load', () => { lbImg.style.maxWidth = `min(100%, ${Math.round(lbImg.naturalWidth / 1.5)}px)`; });
  const show = i => {
    cur = (i + G.length) % G.length;
    lbImg.src = G[cur].src; lbImg.alt = G[cur].alt;
    lbCap.textContent = `${G[cur].alt} — ${cur + 1} / ${G.length}`;
    new Image().src = G[(cur + 1) % G.length].src;
  };
  const open = i => { show(i); lb.showModal(); };
  $$('[data-lb]').forEach(b => b.addEventListener('click', () => open(+b.dataset.lb)));
  $$('[data-lb-src]').forEach(b => b.addEventListener('click', () => open(Math.max(0, G.findIndex(g => g.id === b.dataset.lbSrc)))));
  $('.lb-prev').onclick = () => show(cur - 1);
  $('.lb-next').onclick = () => show(cur + 1);
  $('.lb-close').onclick = () => lb.close();
  lb.addEventListener('click', e => { if (e.target === lb || e.target.tagName === 'FIGURE') lb.close(); });
  addEventListener('keydown', e => { if (!lb.open) return; if (e.key === 'ArrowRight') show(cur + 1); if (e.key === 'ArrowLeft') show(cur - 1); });
  let tx = 0;
  lb.addEventListener('touchstart', e => tx = e.touches[0].clientX, { passive: true });
  lb.addEventListener('touchend', e => { const dx = e.changedTouches[0].clientX - tx; if (Math.abs(dx) > 50) show(cur + (dx < 0 ? 1 : -1)); });

  // ── Calendrier ─────────────────────────────
  const EN = document.documentElement.lang === 'en';
  const LOC = EN ? 'en-GB' : 'fr-FR';
  const T = EN ? {
    dow: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'], busy: 'booked', free: 'available',
    pending: 'Calendar syncing: please confirm your dates on Airbnb or Leboncoin.',
    synced: 'Automatically synchronised with Airbnb and Leboncoin', checked: 'checked on',
    error: 'The calendar is temporarily unavailable: please check availability on Airbnb or Leboncoin.',
  } : {
    dow: ['lun', 'mar', 'mer', 'jeu', 'ven', 'sam', 'dim'], busy: 'réservé', free: 'libre',
    pending: 'Calendrier en cours de synchronisation : confirmez vos dates sur Leboncoin ou Airbnb.',
    synced: 'Synchronisé automatiquement avec Airbnb et Leboncoin', checked: 'vérifié le',
    error: 'Le calendrier est momentanément indisponible : consultez les disponibilités sur Leboncoin ou Airbnb.',
  };
  const cal = $('#cal'), note = $('#cal-note');
  if (!cal) return; // calendrier uniquement sur la page d'accueil
  const MAX_MONTHS = 12;
  const iso = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  const today = iso(new Date());
  let busy = new Set(), offset = 0;

  const perView = () => innerWidth <= 820 ? 1 : innerWidth <= 1100 ? 2 : 3;

  function render() {
    const base = new Date(); base.setDate(1);
    cal.innerHTML = '';
    for (let k = 0; k < 3; k++) {
      const m = new Date(base.getFullYear(), base.getMonth() + offset + k, 1);
      const box = document.createElement('div'); box.className = 'cal-month';
      const title = m.toLocaleDateString(LOC, { month: 'long', year: 'numeric' });
      let html = `<h3>${title}</h3><div class="cal-grid">` + T.dow.map(d => `<span class="dow">${d}</span>`).join('');
      const lead = (m.getDay() + 6) % 7;
      html += '<span></span>'.repeat(lead);
      const days = new Date(m.getFullYear(), m.getMonth() + 1, 0).getDate();
      for (let d = 1; d <= days; d++) {
        const key = iso(new Date(m.getFullYear(), m.getMonth(), d));
        const cls = key < today ? 'past' : busy.has(key) ? 'busy' : 'free';
        const label = `${d} ${title}${cls === 'busy' ? ', ' + T.busy : cls === 'free' ? ', ' + T.free : ''}`;
        html += `<span class="d ${cls}${key === today ? ' today' : ''}" aria-label="${label}">${d}</span>`;
      }
      box.innerHTML = html + '</div>';
      cal.appendChild(box);
    }
    $('#cal-prev').disabled = offset <= 0;
    $('#cal-next').disabled = offset + perView() >= MAX_MONTHS;
  }
  $('#cal-prev').onclick = () => { offset = Math.max(0, offset - perView()); render(); };
  $('#cal-next').onclick = () => { offset = Math.min(MAX_MONTHS - perView(), offset + perView()); render(); };

  // Une nuit est prise si start <= jour < end (end = jour du départ, qui reste libre pour une arrivée)
  function addRange(start, end) {
    const d = new Date(start + 'T12:00:00'), e = new Date(end + 'T12:00:00');
    while (d < e) { busy.add(iso(d)); d.setDate(d.getDate() + 1); }
  }

  render();
  // Fichier mis à jour automatiquement par GitHub Actions (scripts/sync-calendrier.mjs)
  fetch('/calendrier/disponibilites.json?v=' + Date.now()).then(r => r.ok ? r.json() : Promise.reject(r.status)).then(data => {
    busy = new Set();
    (data.blocked || []).forEach(b => addRange(b.start, b.end));
    render();
    note.textContent = !data.sources ? T.pending
      : `${T.synced}${data.verifieLe ? ` · ${T.checked} ` + new Date(data.verifieLe + 'T12:00:00').toLocaleDateString(LOC, { dateStyle: 'long' }) : ''}.`;
  }).catch(() => {
    note.textContent = T.error;
  });
})();
