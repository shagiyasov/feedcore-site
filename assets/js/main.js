/* FeedCore — интерфейсная логика сайта */
(function () {
  'use strict';

  /* ---- Хедер: состояние при скролле ---- */
  var header = document.querySelector('[data-header]');
  if (header) {
    var onScroll = function () {
      header.classList.toggle('is-scrolled', window.scrollY > 24);
    };
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
  }

  /* ---- Мобильное меню ---- */
  var burger = document.querySelector('[data-burger]');
  var menu = document.querySelector('[data-mobile-menu]');
  if (burger && menu) {
    var toggleMenu = function (open) {
      burger.classList.toggle('is-open', open);
      menu.classList.toggle('is-open', open);
      document.body.classList.toggle('no-scroll', open);
      burger.setAttribute('aria-expanded', String(open));
    };
    burger.addEventListener('click', function () {
      toggleMenu(!menu.classList.contains('is-open'));
    });
    menu.querySelectorAll('a').forEach(function (link) {
      link.addEventListener('click', function () { toggleMenu(false); });
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') toggleMenu(false);
    });
  }

  /* ---- Появление блоков при скролле ---- */
  var revealItems = document.querySelectorAll('[data-reveal]');
  if (revealItems.length) {
    if ('IntersectionObserver' in window) {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (!entry.isIntersecting) return;
          var el = entry.target;
          var delay = parseInt(el.getAttribute('data-reveal-delay') || '0', 10);
          setTimeout(function () { el.classList.add('is-visible'); }, delay);
          io.unobserve(el);
        });
      }, { rootMargin: '0px 0px -8% 0px', threshold: 0.12 });
      revealItems.forEach(function (el) { io.observe(el); });
    } else {
      revealItems.forEach(function (el) { el.classList.add('is-visible'); });
    }
  }

  /* ---- Аккордеон FAQ ---- */
  document.querySelectorAll('[data-faq-item]').forEach(function (item) {
    var btn = item.querySelector('[data-faq-q]');
    var panel = item.querySelector('[data-faq-a]');
    if (!btn || !panel) return;
    btn.addEventListener('click', function () {
      var isOpen = item.classList.contains('is-open');
      var group = item.closest('[data-faq]');
      if (group) {
        group.querySelectorAll('[data-faq-item].is-open').forEach(function (other) {
          if (other === item) return;
          other.classList.remove('is-open');
          var otherPanel = other.querySelector('[data-faq-a]');
          if (otherPanel) otherPanel.style.height = '0px';
          var otherBtn = other.querySelector('[data-faq-q]');
          if (otherBtn) otherBtn.setAttribute('aria-expanded', 'false');
        });
      }
      item.classList.toggle('is-open', !isOpen);
      panel.style.height = isOpen ? '0px' : panel.scrollHeight + 'px';
      btn.setAttribute('aria-expanded', String(!isOpen));
    });
  });
  window.addEventListener('resize', function () {
    document.querySelectorAll('[data-faq-item].is-open [data-faq-a]').forEach(function (panel) {
      panel.style.height = panel.scrollHeight + 'px';
    });
  });

  /* ---- Счётчики ---- */
  var counters = document.querySelectorAll('[data-count]');
  if (counters.length && 'IntersectionObserver' in window) {
    var reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var co = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        var el = entry.target;
        var target = parseFloat(el.getAttribute('data-count'));
        var decimals = (el.getAttribute('data-count').split('.')[1] || '').length;
        co.unobserve(el);
        if (reduced) { el.textContent = target.toFixed(decimals); return; }
        var start = performance.now();
        var duration = 1400;
        var tick = function (now) {
          var p = Math.min((now - start) / duration, 1);
          var eased = 1 - Math.pow(1 - p, 3);
          el.textContent = (target * eased).toFixed(decimals);
          if (p < 1) requestAnimationFrame(tick);
        };
        requestAnimationFrame(tick);
      });
    }, { threshold: 0.4 });
    counters.forEach(function (el) { co.observe(el); });
  }

  /* ---- Формы: отправка в Netlify Forms ----
     Заявки видны в панели Netlify (Forms) и уходят на почту, настроенную там же.
     Отправляем через fetch, чтобы человек остался на странице и увидел ответ
     на месте. Поле bot-field — ловушка для спам-ботов, Netlify отсеивает по нему. */
  var PHONE = '+998 98 124-33-44';

  document.querySelectorAll('[data-form]').forEach(function (form) {
    var status = form.querySelector('[data-form-status]');
    var button = form.querySelector('button[type="submit"]');

    var say = function (text, isError) {
      if (!status) return;
      status.textContent = text;
      status.classList.add('is-visible');
      status.classList.toggle('is-error', !!isError);
    };

    form.addEventListener('submit', function (e) {
      e.preventDefault();

      // novalidate выключает браузерную проверку — делаем свою
      var empty = null;
      form.querySelectorAll('[required]').forEach(function (el) {
        if (!empty && !String(el.value || '').trim()) empty = el;
      });
      if (empty) {
        say('Заполните обязательные поля.', true);
        empty.focus();
        return;
      }

      var page = form.querySelector('[name="page"]');
      if (page) page.value = location.pathname;

      var name = (form.querySelector('[name="name"]') || {}).value || '';
      if (button) { button.disabled = true; button.style.opacity = '.6'; }
      say('Отправляем…');

      fetch('/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: new URLSearchParams(new FormData(form)).toString()
      })
        .then(function (r) {
          if (!r.ok) throw new Error(r.status);
          say((name ? name.trim().split(' ')[0] + ', з' : 'З') +
            'аявка отправлена. Менеджер свяжется с вами в течение рабочего дня.');
          form.reset();
        })
        .catch(function () {
          say('Не удалось отправить заявку. Позвоните нам: ' + PHONE, true);
        })
        .then(function () {
          if (button) { button.disabled = false; button.style.opacity = ''; }
        });
    });
  });

  /* ---- Год в футере ---- */
  document.querySelectorAll('[data-year]').forEach(function (el) {
    el.textContent = new Date().getFullYear();
  });

  /* ---- Градиентное свечение, следующее за скроллом ---- */
  var glow = document.querySelector('[data-scroll-glow]');
  if (glow) {
    var ticking = false;
    var paint = function () {
      ticking = false;
      var doc = document.documentElement;
      var max = Math.max(1, doc.scrollHeight - window.innerHeight);
      var y = window.scrollY;
      var progress = Math.min(1, y / max);
      var fadeIn = Math.min(1, y / 420);
      var wave = 0.5 + 0.5 * Math.sin(progress * Math.PI * 3.2 - Math.PI / 2);
      glow.style.setProperty('--sg-o', (fadeIn * (0.45 + 0.55 * wave)).toFixed(3));
      glow.style.setProperty('--sg-top', (26 + 52 * wave).toFixed(1) + '%');
    };
    var onGlowScroll = function () {
      if (ticking) return;
      ticking = true;
      requestAnimationFrame(paint);
    };
    paint();
    window.addEventListener('scroll', onGlowScroll, { passive: true });
    window.addEventListener('resize', onGlowScroll);
  }

  /* ---- Фоновая сцена в hero: угасает при скролле вниз ---- */
  document.querySelectorAll('[data-hero-bg]').forEach(function (heroBg) {
    var heroSection = heroBg.closest('section');
    if (!heroSection) return;
    var paintHeroBg = function () {
      var h = heroSection.offsetHeight || 1;
      var fade = 1 - Math.min(1, window.scrollY / (h * 0.62));
      heroBg.style.setProperty('--hb-o', Math.max(0, fade).toFixed(3));
    };
    paintHeroBg();
    window.addEventListener('scroll', paintHeroBg, { passive: true });
    window.addEventListener('resize', paintHeroBg);
  });

  /* ---- Полоса прогресса чтения ---- */
  var progress = document.querySelector('[data-progress]');
  if (progress) {
    var paintProgress = function () {
      var doc = document.documentElement;
      var max = Math.max(1, doc.scrollHeight - window.innerHeight);
      progress.style.setProperty('--p', Math.min(1, window.scrollY / max).toFixed(4));
    };
    paintProgress();
    window.addEventListener('scroll', paintProgress, { passive: true });
    window.addEventListener('resize', paintProgress);
  }

  /* ---- Полосы состава: растут, когда попадают в экран ---- */
  var bars = document.querySelectorAll('[data-bar]');
  if (bars.length) {
    if ('IntersectionObserver' in window) {
      var bo = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (!entry.isIntersecting) return;
          var el = entry.target;
          var delay = parseInt(el.getAttribute('data-bar-delay') || '0', 10);
          setTimeout(function () { el.classList.add('is-filled'); }, delay);
          bo.unobserve(el);
        });
      }, { threshold: 0.35 });
      bars.forEach(function (el) { bo.observe(el); });
    } else {
      bars.forEach(function (el) { el.classList.add('is-filled'); });
    }
  }

  /* ---- Вкладки ---- */
  document.querySelectorAll('[data-tabs]').forEach(function (group) {
    var buttons = group.querySelectorAll('[data-tab]');
    var panels = group.querySelectorAll('[data-panel]');
    if (!buttons.length) return;
    var activate = function (name) {
      buttons.forEach(function (b) {
        var on = b.getAttribute('data-tab') === name;
        b.classList.toggle('is-active', on);
        b.setAttribute('aria-selected', String(on));
      });
      panels.forEach(function (p) {
        p.classList.toggle('is-active', p.getAttribute('data-panel') === name);
      });
    };
    buttons.forEach(function (b) {
      b.addEventListener('click', function () { activate(b.getAttribute('data-tab')); });
    });
    activate(buttons[0].getAttribute('data-tab'));
  });

  /* ---- Активный шаг: подсвечиваем тот, что сейчас в центре экрана ---- */
  document.querySelectorAll('[data-steps]').forEach(function (group) {
    var items = group.querySelectorAll('.step');
    if (!items.length) return;
    var ticking = false;
    var mark = function () {
      ticking = false;
      var mid = window.innerHeight * 0.42;
      var best = null, bestDist = Infinity;
      items.forEach(function (el) {
        var r = el.getBoundingClientRect();
        if (r.bottom < 0 || r.top > window.innerHeight) return;
        var dist = Math.abs(r.top + r.height / 2 - mid);
        if (dist < bestDist) { bestDist = dist; best = el; }
      });
      items.forEach(function (el) { el.classList.toggle('is-current', el === best); });
    };
    var onStepScroll = function () {
      if (ticking) return;
      ticking = true;
      requestAnimationFrame(mark);
    };
    mark();
    window.addEventListener('scroll', onStepScroll, { passive: true });
    window.addEventListener('resize', onStepScroll);
  });

  /* ---- Лёгкий параллакс снимка в hero ---- */
  var reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (!reducedMotion) {
    document.querySelectorAll('[data-hero-bg] .hero-bg__img').forEach(function (img) {
      var section = img.closest('section');
      if (!section) return;
      var parallaxTicking = false;
      var paintParallax = function () {
        parallaxTicking = false;
        var h = section.offsetHeight || 1;
        var shift = Math.min(1, window.scrollY / h) * 42;
        img.style.transform = 'translate3d(0,' + shift.toFixed(1) + 'px,0) scale(1.06)';
      };
      var onParallax = function () {
        if (parallaxTicking) return;
        parallaxTicking = true;
        requestAnimationFrame(paintParallax);
      };
      paintParallax();
      window.addEventListener('scroll', onParallax, { passive: true });
      window.addEventListener('resize', onParallax);
    });
  }

  /* ---- Лайтбокс: клик по фото открывает его во весь экран ---- */
  var zoomables = document.querySelectorAll('[data-zoom]');
  if (zoomables.length) {
    var box = document.createElement('div');
    box.className = 'lightbox';
    box.setAttribute('aria-hidden', 'true');
    box.innerHTML =
      '<div class="lightbox__inner" role="dialog" aria-modal="true" aria-label="Просмотр фотографии">' +
        '<button class="lightbox__close" type="button" aria-label="Закрыть">' +
          '<svg viewBox="0 0 24 24" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg>' +
        '</button>' +
        '<img alt="">' +
        '<p class="lightbox__cap"></p>' +
      '</div>';
    document.body.appendChild(box);

    var boxImg = box.querySelector('img');
    var boxCap = box.querySelector('.lightbox__cap');
    var boxClose = box.querySelector('.lightbox__close');
    var lastFocus = null;

    var closeBox = function () {
      box.classList.remove('is-open');
      box.setAttribute('aria-hidden', 'true');
      document.body.classList.remove('no-scroll');
      if (lastFocus) lastFocus.focus();
    };
    var openBox = function (src, alt, cap, trigger) {
      lastFocus = trigger || null;
      boxImg.src = src;
      boxImg.alt = alt || '';
      boxCap.textContent = cap || '';
      boxCap.style.display = cap ? '' : 'none';
      box.classList.add('is-open');
      box.setAttribute('aria-hidden', 'false');
      document.body.classList.add('no-scroll');
      boxClose.focus();
    };

    zoomables.forEach(function (el) {
      var img = el.querySelector('img');
      if (!img) return;
      if (!el.hasAttribute('tabindex')) el.setAttribute('tabindex', '0');
      if (!el.hasAttribute('role')) el.setAttribute('role', 'button');
      var open = function () {
        var full = el.getAttribute('data-zoom') || img.currentSrc || img.src;
        var capEl = el.querySelector('.media__cap');
        openBox(full, img.alt, capEl ? capEl.textContent.trim() : '', el);
      };
      el.addEventListener('click', open);
      el.addEventListener('keydown', function (e) {
        if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(); }
      });
    });

    boxClose.addEventListener('click', closeBox);
    box.addEventListener('click', function (e) {
      if (e.target === box || e.target === box.firstElementChild) closeBox();
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && box.classList.contains('is-open')) closeBox();
    });
  }

  /* ---- Декоративные искры ---- */
  document.querySelectorAll('[data-sparks]').forEach(function (host) {
    var count = parseInt(host.getAttribute('data-sparks'), 10) || 12;
    var frag = document.createDocumentFragment();
    for (var i = 0; i < count; i++) {
      var s = document.createElement('i');
      s.className = 'spark';
      s.style.left = (Math.random() * 100).toFixed(2) + '%';
      s.style.top = (Math.random() * 100).toFixed(2) + '%';
      s.style.opacity = (0.25 + Math.random() * 0.5).toFixed(2);
      s.style.transform = 'scale(' + (0.6 + Math.random() * 1.4).toFixed(2) + ')';
      frag.appendChild(s);
    }
    host.appendChild(frag);
  });
})();
