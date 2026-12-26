/* Меню, появление блоков, заявка в WhatsApp, цели аналитики. */
(function () {
  'use strict';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* ── Меню ── */
  var burger = $('.burger'), menu = $('#menu');
  function toggle(open) {
    menu.hidden = !open;
    burger.setAttribute('aria-expanded', String(open));
  }
  burger.addEventListener('click', function () { toggle(menu.hidden); });
  menu.addEventListener('click', function (ev) { if (ev.target.closest('a')) toggle(false); });
  document.addEventListener('keydown', function (ev) {
    if (ev.key === 'Escape' && !menu.hidden) { toggle(false); burger.focus(); }
  });

  /* ── Плавное появление ── */
  var blocks = $$('.rv');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (list) {
      list.forEach(function (x) {
        if (x.isIntersecting) { x.target.classList.add('in'); io.unobserve(x.target); }
      });
    }, { rootMargin: '0px 0px -6% 0px' });
    blocks.forEach(function (b) { io.observe(b); });
  } else {
    blocks.forEach(function (b) { b.classList.add('in'); });
  }

  /* ── Аналитика: включается только после согласия ── */
  var bar = $('#cookies'), ym = bar && bar.dataset.ym, ga = bar && bar.dataset.ga, on = false;
  function load(src) {
    var s = document.createElement('script');
    s.async = true; s.src = src; document.head.appendChild(s);
  }
  function start() {
    if (on) return;
    on = true;
    if (ym) {
      window.ym = window.ym || function () { (window.ym.a = window.ym.a || []).push(arguments); };
      window.ym.l = Date.now();
      load('https://mc.yandex.ru/metrika/tag.js');
      window.ym(Number(ym), 'init', { clickmap: true, trackLinks: true, accurateTrackBounce: true });
    }
    if (ga) {
      window.dataLayer = window.dataLayer || [];
      window.gtag = function () { window.dataLayer.push(arguments); };
      window.gtag('js', new Date());
      window.gtag('config', ga);
      load('https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(ga));
    }
  }
  function goal(name) {
    if (!on) return;
    if (ym) window.ym(Number(ym), 'reachGoal', name);
    if (ga) window.gtag('event', name);
  }
  if (bar) {
    var saved = null;
    try { saved = localStorage.getItem('analytics'); } catch (err) { /* хранилище закрыто */ }
    if (saved === '1') start();
    else if (saved !== '0') bar.hidden = false;
    bar.addEventListener('click', function (ev) {
      var b = ev.target.closest('[data-ok]');
      if (!b) return;
      try { localStorage.setItem('analytics', b.dataset.ok); } catch (err) { /* хранилище закрыто */ }
      bar.hidden = true;
      if (b.dataset.ok === '1') start();
    });
  }
  document.addEventListener('click', function (ev) {
    var a = ev.target.closest('[data-goal]');
    if (a) goal(a.dataset.goal + '_click');
  });

  /* ── Заявка: собираем текст и открываем WhatsApp ── */
  var form = $('#lead'), fields = $$('[data-k]', form), done = $('.done', form);
  function valid(f) {
    if (f.type === 'checkbox') return f.checked;
    var v = f.value.trim();
    return f.dataset.k === 'contact' ? v.replace(/\D/g, '').length >= 10 : v.length > 0;
  }
  function mark(f) {
    var ok = valid(f);
    f.setAttribute('aria-invalid', String(!ok));
    $('#e-' + f.dataset.k).hidden = ok;
    return ok;
  }
  fields.forEach(function (f) {
    f.addEventListener(f.tagName === 'SELECT' || f.type === 'checkbox' ? 'change' : 'input', function () {
      if (f.getAttribute('aria-invalid') === 'true') mark(f);
    });
  });
  form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    var bad = fields.filter(function (f) { return !mark(f); });
    if (bad.length) { bad[0].focus(); return; }
    var lines = [form.dataset.head, ''];
    fields.forEach(function (f) { if (f.dataset.l) lines.push(f.dataset.l + ': ' + f.value.trim()); });
    var q = new URLSearchParams(location.search);
    var src = ['utm_source', 'utm_medium', 'utm_campaign'].map(function (k) { return q.get(k); }).filter(Boolean);
    if (src.length) lines.push(form.dataset.src + ': ' + src.join(' / ').slice(0, 120));
    var url = form.action + '?text=' + encodeURIComponent(lines.join('\n'));
    $('a', done).href = url;
    done.hidden = false;
    goal('form_submit');
    window.open(url, '_blank', 'noopener');
  });
})();
