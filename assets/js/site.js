/* Общая логика сайта: навигация, анимация, каталоги, форма обращения */
{
  const D = window.SB_DATA;
  const body = document.body;
  const pages = body.dataset.page.split(' ');
  const has = k => pages.includes(k);
  const contactUrl = body.dataset.contact;
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const store = {
    get(k) { try { return sessionStorage.getItem(k); } catch { return null; } },
    set(k, v) { try { sessionStorage.setItem(k, v); } catch {} },
    del(k) { try { sessionStorage.removeItem(k); } catch {} }
  };
  const ARR = '<svg class="arr" width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M3 9h12M10 4l5 5-5 5"/></svg>';
  const NE = '<svg class="arr" width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M4 12 12 4M5 4h7v7"/></svg>';
  const CHEV = '<svg width="12" height="8" viewBox="0 0 12 8" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="m1 1 5 5 5-5"/></svg>';
  const CHECK = '<svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="m3 8.5 3 3 7-7"/></svg>';
  const bookUrl = id => `${contactUrl}?s=${encodeURIComponent(id)}`;

  /* ---------- Год в подвале ---------- */
  $$('[data-year]').forEach(n => { n.textContent = new Date().getFullYear(); });

  /* ---------- Шапка и мобильное меню ---------- */
  const head = $('.site-head');
  const onScroll = () => head.classList.toggle('scrolled', window.scrollY > 8);
  onScroll();
  window.addEventListener('scroll', onScroll, { passive: true });
  const burger = $('.burger');
  const setMenu = open => {
    body.classList.toggle('menu-open', open);
    burger.setAttribute('aria-expanded', String(open));
    burger.setAttribute('aria-label', open ? 'Закрыть меню' : 'Открыть меню');
  };
  burger.addEventListener('click', () => setMenu(!body.classList.contains('menu-open')));
  $$('#site-nav a').forEach(a => a.addEventListener('click', () => setMenu(false)));
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && body.classList.contains('menu-open')) { setMenu(false); burger.focus(); } });
  window.matchMedia('(min-width: 901px)').addEventListener('change', e => { if (e.matches) setMenu(false); });

  /* ---------- Деликатное появление ---------- */
  const reveal = () => {
    const items = $$('[data-reveal]:not(.in)');
    if (!('IntersectionObserver' in window)) { items.forEach(n => n.classList.add('in')); return; }
    const revealObs = new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting) { e.target.classList.add('in'); revealObs.unobserve(e.target); }
    }), { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    items.forEach(n => revealObs.observe(n));
  };
  reveal();

  /* Сохраняем выбор при переходе в форму (резерв на случай потери параметров URL) */
  document.addEventListener('click', e => {
    const a = e.target.closest('a[href*="?s="], a[href*="?topic="]');
    if (!a) return;
    const u = new URL(a.href, location.href);
    if (u.searchParams.get('s')) { store.set('sb-s', u.searchParams.get('s')); store.del('sb-topic'); }
    if (u.searchParams.get('topic')) { store.set('sb-topic', u.searchParams.get('topic')); store.del('sb-s'); }
  });

  /* ---------- Однофайловая версия: маршрутизация по #адресу ---------- */
  if (body.dataset.single) {
    const routes = $$('[data-route]');
    const go = () => {
      const raw = decodeURIComponent(location.hash.slice(1));
      const [main, anchor] = raw.split('#');
      const [name, query] = (main || 'home').split('?');
      let route = routes.find(r => r.dataset.route === name);
      let target = null;
      if (!route) { target = name ? document.getElementById(name) : null; route = target ? target.closest('[data-route]') : routes[0]; }
      const changed = route.hidden;
      document.querySelectorAll('dialog[open]').forEach(d => d.close());
      routes.forEach(r => { r.hidden = r !== route; });
      $$('#site-nav a').forEach(a => {
        if (a.getAttribute('href') === '#' + route.dataset.route) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current');
      });
      if (route.dataset.route === 'book' && window.SB_prefill && query) window.SB_prefill(new URLSearchParams(query));
      document.title = route.dataset.title;
      if (anchor) target = document.getElementById(anchor);
      if (target) target.scrollIntoView(); else if (changed) window.scrollTo(0, 0);
      $$('[data-reveal]', route).forEach(n => n.classList.add('in'));
    };
    addEventListener('hashchange', go);
    setTimeout(go);
  }

  /* ---------- Консультации ---------- */
  if (has('consultations')) {
    const rows = $('#c-rows');
    const count = $('#c-count');
    const areaName = { rk: 'Трудовое законодательство РК', aifc: 'Законодательство МФЦА', hr: 'HR-менеджмент' };
    let filter = 'all';
    rows.innerHTML = D.consultations.map(x => `
      <div class="pl-item" data-area="${esc(x.area)}" id="svc-${esc(x.id)}">
        <div class="pl-row">
          <div class="t"><h3>${esc(x.title)}<small>${esc(x.description)}</small></h3></div>
          <div class="metas"><div class="fmt"><span class="sr">Формат: </span>${esc(x.format)}</div><div class="dur"><span class="sr">Продолжительность: </span>${esc(x.duration)}</div></div>
          <div class="pr"><span class="sr">Стоимость: </span>${esc(D.price(x))}</div>
          <div class="acts">
            <button class="more" type="button" aria-expanded="false" aria-controls="det-${esc(x.id)}">Подробнее ${CHEV}</button>
            <a class="btn sm" href="${bookUrl(x.id)}">Записаться</a>
          </div>
        </div>
        <div class="pl-detail" id="det-${esc(x.id)}" role="region" aria-label="Подробнее: ${esc(x.title)}, ${esc(x.duration)}"><div><div class="inner">
          <div><h4>Что входит</h4><p>${esc(x.description)}</p></div>
          <div><h4>Стоимость</h4><p>${esc(D.price(x))}. ${x.from ? 'Окончательная стоимость зависит от объема и согласовывается до начала работы.' : 'Формат, сроки и возможность участия согласовываются предварительно.'}</p></div>
          <div><h4>Перед консультацией</h4><p>Кратко опишите ситуацию в форме. Не включайте чувствительные данные в первый запрос — условия конфиденциальности можно согласовать до передачи документов.</p></div>
        </div></div></div>
      </div>`).join('');

    const apply = () => {
      let n = 0;
      $$('.pl-item', rows).forEach(it => {
        const show = filter === 'all' || it.dataset.area === filter;
        it.hidden = !show; if (show) n++;
      });
      $$('#c-filter button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.f === filter)));
      count.textContent = filter === 'all' ? `Все форматы: ${n}` : `${areaName[filter]}: ${n} ${n === 1 ? 'формат' : n < 5 ? 'формата' : 'форматов'}`;
    };
    $$('#c-filter button').forEach(b => b.addEventListener('click', () => { filter = b.dataset.f; apply(); }));
    $$('[data-set-filter]').forEach(a => a.addEventListener('click', () => { filter = a.dataset.setFilter; apply(); }));
    rows.addEventListener('click', e => {
      const b = e.target.closest('.more'); if (!b) return;
      const it = b.closest('.pl-item');
      const open = !it.classList.contains('open');
      it.classList.toggle('open', open);
      b.setAttribute('aria-expanded', String(open));
    });
    apply();
    addEventListener('claude:export', e => e.detail.setRows('#c-list', D.consultations.map(x => ({ 'Услуга': x.title, 'Формат': x.format, 'Продолжительность': x.duration, 'Стоимость': D.price(x), 'Описание': x.description }))));
  }

  /* ---------- GoodHR Store ---------- */
  const logo = body.dataset.logo;
  const cover = (x, tag = 'div') => `
    <${tag} class="cover ${x.category === 'aifc' ? 'aifc' : ''}" ${tag === 'button' ? `type="button" data-open="${esc(x.id)}" aria-label="Подробнее о комплекте «${esc(x.title)}»"` : 'aria-hidden="true"'}>
      <span class="sheet s1"></span><span class="sheet s2"></span>
      <span class="sheet s3"><span class="lg"><img src="${logo}" alt="" width="16" height="11">GoodHR</span><span class="tt">${esc(x.title)}</span><span class="rule"></span><span class="ln"></span><span class="ln s"></span><span class="ln"></span><span class="cat">${esc(x.meta)}</span></span>
    </${tag}>`;

  if (has('store')) {
    const grid = $('#p-grid');
    const search = $('#p-search');
    const count = $('#p-count');
    let filter = 'all';
    const render = () => {
      const q = search.value.toLowerCase().trim();
      const list = D.products.filter(x => (filter === 'all' || x.category === filter) && `${x.title} ${x.description} ${x.meta} ${x.includes.join(' ')}`.toLowerCase().includes(q));
      grid.innerHTML = list.length ? list.map(x => `
        <article class="product">
          ${cover(x, 'button')}
          <div class="p-body">
            <div class="p-top"><span>${esc(x.meta)}</span><span class="status">Готовится</span></div>
            <h3>${esc(x.title)}</h3>
            <p>${esc(x.description)}</p>
            <div class="p-price"><b>${esc(D.price(x))}</b><small>планируемая цена</small></div>
            <div class="p-acts"><a class="btn sm" href="${bookUrl(x.id)}">Узнать о выпуске</a><button class="more" type="button" data-open="${esc(x.id)}">Состав</button></div>
          </div>
        </article>`).join('') : '<p class="empty">Ничего не найдено. Измените запрос или категорию.</p>';
      count.textContent = `Найдено: ${list.length} из ${D.products.length}`;
      $$('#p-filter button').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.f === filter)));
    };
    $$('#p-filter button').forEach(b => b.addEventListener('click', () => { filter = b.dataset.f; render(); }));
    search.addEventListener('input', render);
    render();

    const dlg = $('#dlg');
    const content = $('#dlg-content');
    let lastFocus = null;
    const open = id => {
      const x = D.find(id); if (!x) return;
      lastFocus = document.activeElement;
      content.innerHTML = `<div class="dlg-grid">${cover(x)}
        <div class="dlg-body">
          <div class="p-top"><span>${esc(x.meta)} · GoodHR Store</span></div>
          <h2 id="dlg-title">${esc(x.title)}</h2>
          <span class="status">Готовится к выпуску</span>
          <p class="muted">${esc(x.description)}</p>
          <div class="p-price" style="padding-top:0"><b>${esc(D.price(x))}</b><small>планируемая цена</small></div>
          <h3 style="font-size:17px;margin-top:4px">Планируемое содержание</h3>
          <ul>${x.includes.map(i => `<li>${CHECK}<span>${esc(i)}</span></li>`).join('')}</ul>
          <p class="note">Планируются редактируемые материалы, ссылки на нормы и дата актуализации. Состав и стоимость будут подтверждены к выпуску. Оплата сейчас не принимается.</p>
          <div class="actions"><a class="btn" href="${bookUrl(x.id)}">Узнать о выпуске ${ARR}</a><button class="btn ghost" type="button" data-close>Закрыть</button></div>
        </div></div>`;
      if (typeof dlg.showModal === 'function') dlg.showModal(); else dlg.setAttribute('open', '');
      $('.dlg-x', dlg).focus();
    };
    const close = () => { if (dlg.open) dlg.close(); };
    document.addEventListener('click', e => {
      const o = e.target.closest('[data-open]'); if (o) open(o.dataset.open);
      if (e.target.closest('[data-close]')) close();
    });
    dlg.addEventListener('click', e => { if (e.target === dlg) close(); });
    dlg.addEventListener('close', () => { if (lastFocus) lastFocus.focus(); });
    addEventListener('claude:export', e => e.detail.setRows('#p-grid', D.products.map(x => ({ 'Комплект': x.title, 'Категория': x.meta, 'Описание': x.description, 'Планируемая цена': D.price(x), 'Содержание': x.includes.join('; '), 'Статус': 'Готовится' }))));
  }

  /* ---------- Сертификаты ---------- */
  const certDlg = document.getElementById('cert-dlg');
  if (certDlg) {
    const img = document.getElementById('cert-img');
    let certFrom = null;
    const closeCert = () => { if (certDlg.open) certDlg.close(); };
    document.addEventListener('click', e => {
      const c = e.target.closest('[data-cert]');
      if (c) {
        certFrom = c;
        img.src = c.dataset.cert; img.alt = c.dataset.certAlt || '';
        certDlg.setAttribute('aria-label', c.dataset.certAlt || 'Сертификат');
        if (typeof certDlg.showModal === 'function') certDlg.showModal(); else certDlg.setAttribute('open', '');
        $('.dlg-x', certDlg).focus();
      }
      if (e.target.closest('[data-cert-close]')) closeCert();
    });
    certDlg.addEventListener('click', e => { if (e.target === certDlg) closeCert(); });
    certDlg.addEventListener('close', () => { if (certFrom) certFrom.focus(); });
  }

  /* ---------- Запись: форма ---------- */
  if (has('book')) {
    const form = $('#req');
    const topic = $('#f-topic');
    const service = $('#f-service');
    const name = $('#f-name');
    const msg = $('#f-msg');
    const TOPIC_KEYS = { rk: 'Трудовое законодательство РК', aifc: 'Законодательство МФЦА', hr: 'Управление персоналом', store: 'GoodHR Store', training: 'Обучение', business: 'Корпоративное сотрудничество' };
    const GROUPS = [['Консультации', D.consultations], ['GoodHR Store', D.products], ['Обучение', D.training], ['Корпоративный консалтинг', D.business]];
    const label = x => `${x.title} · ${x.meta} · ${D.price(x)}${x.kind === 'product' ? ' (планируемая цена)' : ''}`;

    topic.innerHTML = '<option value="">Выберите направление</option>' + D.topics.map(t => `<option>${esc(t)}</option>`).join('');
    const fillServices = keep => {
      const t = topic.value;
      const pick = list => (!t || t === 'Другое') ? list : list.filter(x => x.topic === t);
      service.innerHTML = '<option value="">Помогите выбрать формат</option>' + GROUPS.map(([g, list]) => {
        const items = pick(list); if (!items.length) return '';
        return `<optgroup label="${esc(g)}">${items.map(x => `<option value="${esc(x.id)}">${esc(label(x))}</option>`).join('')}</optgroup>`;
      }).join('');
      if (keep && $$('option', service).some(o => o.value === keep)) service.value = keep;
      mark();
    };
    const mark = () => $('#f-service-wrap').classList.toggle('filled', !!service.value);
    const select = id => {
      const x = D.find(id); if (!x) return false;
      topic.value = x.topic; fillServices(id);
      msg.placeholder = x.kind === 'product' || x.soon ? 'Можно указать, что особенно интересует в комплекте' : 'Кратко опишите задачу. Не указывайте чувствительные данные в первом запросе.';
      return true;
    };
    topic.addEventListener('change', () => fillServices(service.value));
    service.addEventListener('change', () => { const x = D.find(service.value); if (x) { topic.value = x.topic; fillServices(x.id); } mark(); });

    // Предзаполнение из каталога: ?s=id или ?topic=key, резерв — sessionStorage
    const prefill = qs => {
      const sId = qs.get('s') || (!qs.get('topic') && store.get('sb-s'));
      const tKey = qs.get('topic') || (!sId && store.get('sb-topic'));
      if (sId && select(sId)) { /* выбрано */ }
      else if (tKey && TOPIC_KEYS[tKey]) { topic.value = TOPIC_KEYS[tKey]; fillServices(); }
      store.del('sb-s'); store.del('sb-topic');
    };
    fillServices();
    prefill(new URLSearchParams(location.search));
    window.SB_prefill = prefill;

    const CH = {
      tg: { name: 'Telegram', url: 'https://t.me/SholpanAstana', act: 'Скопировать и открыть Telegram' },
      mail: { name: 'E-mail', url: 'mailto:baimuldinova@gmail.com', act: 'Открыть почтовую программу' },
      ig: { name: 'Instagram Direct', url: 'https://www.instagram.com/goodhr_/', act: 'Скопировать и открыть Instagram' }
    };
    const copyState = $('#copy-state');
    const copy = async () => {
      const t = $('#draft').value;
      try { await navigator.clipboard.writeText(t); copyState.textContent = 'Текст скопирован — вставьте его в сообщение.'; return true; }
      catch { $('#draft').select(); copyState.textContent = 'Скопировать автоматически не удалось — текст выделен, скопируйте его вручную.'; return false; }
    };

    form.addEventListener('submit', e => {
      e.preventDefault();
      if (!name.value.trim()) {
        name.setAttribute('aria-invalid', 'true');
        name.focus();
        if (!$('#name-err')) name.insertAdjacentHTML('afterend', '<span class="hint" id="name-err" style="color:#9B2C2C">Пожалуйста, укажите имя.</span>');
        name.setAttribute('aria-describedby', 'name-err');
        return;
      }
      name.removeAttribute('aria-invalid'); $('#name-err')?.remove();
      const x = D.find(service.value);
      const ch = form.channel.value;
      const text = [
        `Здравствуйте, Шолпан! Меня зовут ${name.value.trim()}.`,
        `Направление: ${topic.value || 'не указано'}`,
        x ? `Интересует: ${label(x)}` : 'Интересует: помощь с выбором формата',
        `Комментарий: ${msg.value.trim() || 'Прошу сообщить условия и доступность.'}`,
        `Удобный способ связи: ${CH[ch].name}`
      ].join('\n');
      $('#draft').value = text;
      const mailto = `mailto:baimuldinova@gmail.com?subject=${encodeURIComponent('Запрос HR Advisory / GoodHR')}&body=${encodeURIComponent(text)}`;
      const order = [ch, ...Object.keys(CH).filter(k => k !== ch)];
      $('#send-actions').innerHTML = order.map((k, i) => {
        const href = k === 'mail' ? mailto : CH[k].url;
        const ext = k === 'mail' ? '' : ' target="_blank" rel="noopener"';
        return `<a class="btn ${i ? 'ghost sm' : ''}" href="${esc(href)}"${ext} data-ch="${k}">${i ? CH[k].name : CH[k].act} ${i ? NE : ARR}</a>`;
      }).join('') + '<button class="btn ghost sm" type="button" id="copy-btn">Скопировать текст</button>';
      $('#result-st').innerHTML = `<b>Сообщение подготовлено, но ещё не отправлено.</b> Проверьте текст и отправьте его через ${esc(CH[ch].name)}${ch === 'mail' ? ' на baimuldinova@gmail.com' : ch === 'tg' ? ' — @SholpanAstana' : ' — @goodhr_'}.`;
      copyState.textContent = '';
      const res = $('#result');
      res.hidden = false;
      res.focus({ preventScroll: true });
      res.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'nearest' });
    });
    $('#result').addEventListener('click', e => {
      if (e.target.closest('#copy-btn')) { copy(); return; }
      const a = e.target.closest('[data-ch]');
      if (a && a.dataset.ch !== 'mail') copy();   // копируем и даем ссылке открыться
      if (a && a.dataset.ch === 'mail') copyState.textContent = 'Если почтовая программа не открылась, скопируйте текст и отправьте его на baimuldinova@gmail.com.';
    });
  }
}
