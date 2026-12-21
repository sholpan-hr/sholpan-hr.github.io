#!/usr/bin/env python3
"""Сборка статического многостраничного сайта.

  python3 build.py                 -> dist/     (чистые URL: /consultations/ ... для хостинга)
  python3 build.py --relative      -> preview/  (относительные ссылки .../index.html, работают без сервера)
  SITE_URL=https://example.kz python3 build.py   -> добавит canonical, og:url и sitemap.xml
  BASE_PATH=/sholpan-site python3 build.py       -> для сайта не в корне домена (GitHub Pages проекта)

Страницы лежат в src/pages/*.html. Первая строка каждой страницы — JSON в HTML-комментарии с метаданными.
Плейсхолдеры: {{root}} — путь к корню; {{href:key}} — ссылка на страницу; {{shape:N}} — абстрактная форма.
"""
import json, os, re, shutil, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SINGLE = '--single' in sys.argv
REL = '--relative' in sys.argv
OUT = os.path.join(ROOT, 'preview' if REL else 'dist')
SITE_URL = os.environ.get('SITE_URL', '').rstrip('/')
# Если сайт лежит не в корне домена (например, GitHub Pages: user.github.io/sholpan-site/), BASE_PATH=/sholpan-site
BASE = '/' + os.environ.get('BASE_PATH', '').strip('/') if os.environ.get('BASE_PATH', '').strip('/') else ''

PAGES = {  # key: (slug, nav label)
    'home': ('', 'Главная'),
    'consultations': ('consultations', 'Консультации'),
    'store': ('store', 'HR-магазин'),
    'training': ('training', 'Обучение'),
    'business': ('business', 'Бизнесу'),
    'about': ('about', 'Обо мне'),
    'contact': ('contact', 'Контакты'),
    'book': ('book', 'Запись на консультацию'),
}
NAV = ['consultations', 'store', 'training', 'business', 'about', 'contact']

TG = 'https://t.me/SholpanAstana'
GOODHR_TG = 'https://t.me/kadrovikkz'
IG = 'https://www.instagram.com/goodhr_/'
LI = 'https://www.linkedin.com/in/sholpan-baimuldinova/'
MAIL = 'baimuldinova@gmail.com'


def root_for(key):
    slug = PAGES[key][0]
    if SINGLE:
        return ''
    if not REL:
        return BASE + '/'
    return '../' if slug else ''


def href(key, frm):
    slug = PAGES[key][0]
    if SINGLE:
        return '#' + key
    if REL:
        r = root_for(frm)
        return r + (slug + '/' if slug else '') + 'index.html'
    return BASE + '/' + (slug + '/' if slug else '')


def shape(n, uid):
    """Минималистичная абстрактная графика. 1 — мягкие круги для светлых панелей, 2 — тонкие дуги для синих секций."""
    if n == 1:
        return '''<svg viewBox="0 0 600 600" aria-hidden="true" focusable="false">
<circle cx="300" cy="300" r="290" fill="#E9EEF6"/><circle cx="300" cy="300" r="205" fill="#F5F7FA" fill-opacity=".55"/></svg>'''
    return '''<svg viewBox="0 0 800 800" aria-hidden="true" focusable="false" fill="none" stroke="#FFFFFF">
<circle cx="400" cy="400" r="398" stroke-opacity=".08"/><circle cx="400" cy="400" r="300" stroke-opacity=".07"/>
<circle cx="400" cy="400" r="200" stroke-opacity=".06"/></svg>'''


def _i(body, size=24):
    return (f'<svg class="i" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{body}</svg>')


ICON = {
    'arr': '<svg class="arr" width="18" height="18" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M3 9h12M10 4l5 5-5 5"/></svg>',
    'ne': '<svg class="arr" width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M4 12 12 4M5 4h7v7"/></svg>',
    'info': _i('<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/>', 20),
    'shield': _i('<path d="M12 3 5 6v5.5c0 4.3 3 7.7 7 9.5 4-1.8 7-5.2 7-9.5V6l-7-3Z"/><path d="m9 12 2 2 4-4"/>', 26),
    'consult': _i('<path d="M4 5.5h11a1.5 1.5 0 0 1 1.5 1.5v6a1.5 1.5 0 0 1-1.5 1.5H9l-3.5 3v-3H4A1.5 1.5 0 0 1 2.5 13V7A1.5 1.5 0 0 1 4 5.5Z"/><path d="M16.5 9h3A1.5 1.5 0 0 1 21 10.5v5.5a1.5 1.5 0 0 1-1.5 1.5H19v2.5L16 17.5h-3"/>'),
    'docs': _i('<path d="M8 3.5h7l4 4V18a1.5 1.5 0 0 1-1.5 1.5h-9.5A1.5 1.5 0 0 1 6.5 18V5A1.5 1.5 0 0 1 8 3.5Z"/><path d="M15 3.5V7.5h4M9.5 11.5h6M9.5 14.5h6"/><path d="M4.5 7v13a1.5 1.5 0 0 0 1.5 1.5h9"/>'),
    'train': _i('<rect x="3" y="4" width="18" height="12" rx="1.5"/><path d="M8 20h8M12 16v4M7.5 12l3-3 2.5 2 3.5-3.5"/>'),
    'biz': _i('<rect x="3" y="7.5" width="18" height="12" rx="1.5"/><path d="M9 7.5V5.5A1.5 1.5 0 0 1 10.5 4h3A1.5 1.5 0 0 1 15 5.5v2M3 12.5h18M10.5 12.5v1.5h3v-1.5"/>'),
    'scale': _i('<path d="M12 4v16M7 20h10M5 7h14M12 4.5 8 7M12 4.5 16 7"/><path d="m5 7-2.5 6a3 3 0 0 0 5 0L5 7ZM19 7l-2.5 6a3 3 0 0 0 5 0L19 7Z"/>'),
    'bank': _i('<path d="m3 9 9-5 9 5M4.5 9v9M9 9v9M15 9v9M19.5 9v9M3 20.5h18"/>'),
    'people': _i('<circle cx="9" cy="8" r="3.2"/><path d="M3 19.5c.6-3.3 3-5.5 6-5.5s5.4 2.2 6 5.5"/><circle cx="17" cy="9" r="2.5"/><path d="M16.5 14c2.4.2 4 2 4.5 4.5"/>'),
    'chart': _i('<path d="M4 20V10M10 20V4M16 20v-7M21 20.5H3"/>'),
    'target': _i('<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="4.5"/><circle cx="12" cy="12" r="1"/>'),
    'compass': _i('<circle cx="12" cy="12" r="8.5"/><path d="m15.5 8.5-2 5-5 2 2-5 5-2Z"/>'),
    'file': _i('<path d="M7 3.5h7.5l3.5 3.5V19a1.5 1.5 0 0 1-1.5 1.5h-9.5A1.5 1.5 0 0 1 5.5 19V5A1.5 1.5 0 0 1 7 3.5Z"/><path d="M9 11h6M9 14.5h6M9 7.5h2.5"/>'),
    'search': _i('<path d="M4 6h16M4 12h10M4 18h7"/><circle cx="17.5" cy="16.5" r="2.5"/><path d="m19.5 18.5 2 2"/>'),
    'session': _i('<circle cx="12" cy="7" r="2.5"/><circle cx="5.5" cy="13" r="2"/><circle cx="18.5" cy="13" r="2"/><path d="M8 20c.5-2.5 2-4 4-4s3.5 1.5 4 4M2.5 20c.3-1.6 1.3-2.7 3-2.7M21.5 20c-.3-1.6-1.3-2.7-3-2.7"/>'),
    'award': _i('<circle cx="12" cy="9" r="5.5"/><path d="m8.5 13.5-1.5 7 5-2.5 5 2.5-1.5-7"/>'),
    'globe': _i('<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17M12 3.5c2.5 2.5 3.5 5.5 3.5 8.5s-1 6-3.5 8.5c-2.5-2.5-3.5-5.5-3.5-8.5s1-6 3.5-8.5Z"/>'),
    'mail': _i('<rect x="3" y="5.5" width="18" height="13" rx="1.5"/><path d="m3.5 6.5 8.5 6.5 8.5-6.5"/>'),
    'send': _i('<path d="M20.5 4 3.5 10.8l6.3 2.4 2.4 6.3L20.5 4ZM9.8 13.2 20.5 4"/>'),
    'cam': _i('<rect x="3.5" y="3.5" width="17" height="17" rx="5"/><circle cx="12" cy="12" r="4"/><path d="M17 7h.01"/>'),
    'in': _i('<rect x="3.5" y="3.5" width="17" height="17" rx="2.5"/><path d="M8 10.5V16M8 7.8v.01M11.5 16v-5.5M11.5 13c0-1.6 1-2.5 2.3-2.5s2.2.9 2.2 2.5v3"/>'),
}


def header(key):
    links = ''.join(
        f'<a href="{href(k, key)}"{" aria-current=page" if k == key else ""}>{PAGES[k][1]}</a>' for k in NAV)
    return f'''<a class="skip" href="#main">Перейти к содержанию</a>
<header class="site-head" id="top">
  <div class="wrap head-in">
    <a class="brand" href="{href('home', key)}" aria-label="Шолпан Баймульдинова — на главную">
      <span class="mono" aria-hidden="true">SB</span>
      <span class="brand-name"><b>Шолпан Баймульдинова</b><small>HR Advisory</small></span>
    </a>
    <nav class="nav" id="site-nav" aria-label="Основное меню">
      {links}
      <a class="btn sm nav-cta" href="{href('book', key)}"{" aria-current=page" if key == "book" else ""}><span class="lg-only">Записаться на консультацию</span><span class="sm-only">Записаться</span></a>
    </nav>
    <button class="burger" type="button" aria-label="Открыть меню" aria-expanded="false" aria-controls="site-nav"><i></i></button>
  </div>
</header>'''


def footer(key):
    h = lambda k: href(k, key)
    soc = lambda url, ico, name, sub, ext=True: (f'<a href="{url}"{" target=_blank rel=noopener" if ext else ""}>'
                                                f'<span class="s-ico">{ICON[ico]}</span><span><b>{name}</b><small>{sub}</small></span>{ICON["ne"]}</a>')
    cta = '' if key == 'book' else f'''
    <div class="foot-cta">
      <div data-reveal>
        <span class="pill on-dark">Первый шаг</span>
        <h2>Обсудим вашу задачу</h2>
        <p class="lead">Кратко опишите вопрос — я помогу определить подходящий формат. Условия сотрудничества согласуем до начала работы.</p>
        <div class="actions"><a class="btn light" href="{h('book')}">Записаться на консультацию {ICON['arr']}</a></div>
      </div>
      <div class="socials" data-reveal style="--d:.08s">
        {soc(TG, 'send', 'Telegram', '@SholpanAstana')}
        {soc(IG, 'cam', 'Instagram', '@goodhr_')}
        {soc(LI, 'in', 'LinkedIn', 'Шолпан Баймульдинова')}
      </div>
    </div>'''
    return f'''<footer class="site-foot">
  <div class="foot-shape">{shape(2, 'f')}</div>
  <div class="wrap">{cta}
    <div class="foot-grid">
      <div class="foot-brand">
        <a class="brand" href="{h('home')}"><span class="mono" aria-hidden="true">SB</span><span class="brand-name"><b>Шолпан Баймульдинова</b><small>HR Advisory</small></span></a>
        <p>Независимая экспертная практика. Трудовое законодательство РК и МФЦА, управление персоналом и HR-стратегия. Астана, онлайн и очно по согласованию.</p>
        <a class="goodhr-mini" href="{GOODHR_TG}" target="_blank" rel="noopener"><img src="{{{{root}}}}assets/img/goodhr-circle-light.png" alt="" width="32" height="32">Экспертный проект GoodHR</a>
      </div>
      <div>
        <h4>Услуги</h4>
        <ul><li><a href="{h('consultations')}">Консультации</a></li><li><a href="{h('store')}">GoodHR Store</a></li><li><a href="{h('training')}">Обучение</a></li><li><a href="{h('business')}">Бизнесу</a></li></ul>
      </div>
      <div>
        <h4>Эксперт</h4>
        <ul><li><a href="{h('about')}">Обо мне</a></li><li><a href="{h('book')}">Запись на консультацию</a></li><li><a href="{h('book')}#faq">Частые вопросы</a></li><li><a href="{h('contact')}">Контакты</a></li></ul>
      </div>
      <div>
        <h4>Связь</h4>
        <ul><li><a href="{TG}" target="_blank" rel="noopener">Telegram · @SholpanAstana</a></li><li><a href="mailto:{MAIL}">{MAIL}</a></li><li><a href="{IG}" target="_blank" rel="noopener">Instagram · @goodhr_</a></li><li><a href="{GOODHR_TG}" target="_blank" rel="noopener">GoodHR · Telegram</a></li><li><a href="{LI}" target="_blank" rel="noopener">LinkedIn</a></li></ul>
      </div>
    </div>
    <div class="foot-base"><span>© <span data-year>2026</span> Шолпан Баймульдинова · HR Advisory</span><span>Консультации носят экспертный и информационно-практический характер</span></div>
  </div>
</footer>'''


_SKIP = re.compile(r'<(script|style|textarea|title|select|svg|header|button)\b.*?</\1>|<a [^>]*class="btn[^"]*"[^>]*>.*?</a>', re.S)
_HYPH = re.compile(r'(?<=[0-9A-Za-zА-Яа-яЁё])-(?=[0-9A-Za-zА-Яа-яЁё])')  # дефис + word joiner: без переноса после дефиса


def typo(html):
    """Строки не заканчиваются тире или дефисом: слова через дефис не переносятся, тире прижимается к следующему слову."""
    out, pos = [], 0
    def fix(text):
        parts = re.split(r'(<[^>]+>)', text)
        for i, t in enumerate(parts):
            if i % 2 or not t.strip():
                continue
            t = re.sub(r'(^|\s)— ', '\\1—\u00a0', t)
            t = _HYPH.sub('-\u2060', t)
            parts[i] = t
        return ''.join(parts)
    body_start = html.find('<body')
    head, body = (html[:body_start], html[body_start:]) if body_start >= 0 else ('', html)
    for m in _SKIP.finditer(body):
        out.append(fix(body[pos:m.start()]))
        out.append(m.group(0))
        pos = m.end()
    out.append(fix(body[pos:]))
    return head + ''.join(out)


def page(key, meta, body):
    root = root_for(key)
    title = meta['title']
    desc = meta['description']
    canon = ''
    if SITE_URL:
        url = SITE_URL + '/' + (PAGES[key][0] + '/' if PAGES[key][0] else '')
        canon = f'<link rel="canonical" href="{url}">\n<meta property="og:url" content="{url}">\n<meta property="og:image" content="{SITE_URL}/assets/img/og.jpg">\n'
    ld = ''
    if key == 'home':
        ld = '<script type="application/ld+json">' + json.dumps({
            "@context": "https://schema.org", "@type": "ProfessionalService",
            "name": "Шолпан Баймульдинова · HR Advisory",
            "description": desc, "areaServed": "KZ", "email": MAIL,
            "address": {"@type": "PostalAddress", "addressLocality": "Астана", "addressCountry": "KZ"},
            "founder": {"@type": "Person", "name": "Шолпан Баймульдинова",
                        "jobTitle": "Chief Corporate Officer, Board Secretary — AFSA",
                        "hasCredential": ["SPHR(i)", "Associate CIPD"],
                        "sameAs": [LI, IG, TG]}}, ensure_ascii=False) + '</script>\n'
    html = f'''<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="claude:search" content="Многостраничный сайт независимого HR-консультанта: консультации по трудовому законодательству Казахстана и МФЦА, каталог цифровых HR-продуктов, обучение, корпоративный консалтинг и форма записи. Премиальный редакционный дизайн в темно-синих, молочных и золотых тонах. Похоже на сайт бутикового консалтингового агентства или личный бренд эксперта.">
<meta name="description" content="{desc}">
<meta name="theme-color" content="#0C192B">
<meta property="og:type" content="website">
<meta property="og:locale" content="ru_RU">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
{canon}<link rel="icon" href="{root}assets/img/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Manrope:wght@300;400;500;600;700&display=swap">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Onest:wght@300;400;500;600;700&text=%D3%98%D3%99%D2%92%D2%93%D2%9A%D2%9B%D2%A2%D2%A3%D2%B0%D2%B1%D2%AE%D2%AF%D2%BA%D2%BB%D3%A8%D3%A9&display=swap">
<link rel="stylesheet" href="{root}assets/css/site.css">
{meta.get('preload', '')}{ld}<script>document.documentElement.classList.add('js')</script>
</head>
<body data-page="{key}" data-contact="{href('book', key)}" data-logo="{root}assets/img/goodhr-mark-navy.png">
{header(key)}
<main id="main">
{body}
</main>
{footer(key)}
{meta.get('dialog', '')}<script src="{root}assets/js/data.js"></script>
<script src="{root}assets/js/site.js"></script>
</body>
</html>
'''
    return resolve(html, key)


def resolve(html, key):
    html = html.replace('{{root}}', root_for(key))
    html = re.sub(r'\{\{href:(\w+)\}\}', lambda m: href(m.group(1), key), html)
    n = [0]
    def sh(m):
        n[0] += 1
        return shape(int(m.group(1)), f'{key[:3]}{n[0]}')
    html = re.sub(r'\{\{shape:(\d)\}\}', sh, html)
    html = re.sub(r'\{\{icon:(\w+)\}\}', lambda m: ICON[m.group(1)], html)
    for k, v in {'TG': TG, 'GOODHR_TG': GOODHR_TG, 'IG': IG, 'LI': LI, 'MAIL': MAIL}.items():
        html = html.replace('{{' + k + '}}', v)
    left = re.findall(r'\{\{[^}]*\}\}', html)
    if left:
        raise SystemExit(f'{key}: unresolved placeholders {left}')
    return html


def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    shutil.copytree(os.path.join(ROOT, 'assets'), os.path.join(OUT, 'assets'))
    for key, (slug, _) in PAGES.items():
        src = open(os.path.join(ROOT, 'src', 'pages', (key) + '.html'), encoding='utf-8').read()
        first, body = src.split('\n', 1)
        meta = json.loads(first.strip()[4:-3])
        if 'dialog' in meta and meta['dialog'] is True:
            meta['dialog'] = open(os.path.join(ROOT, 'src', 'partials', 'dialog.html'), encoding='utf-8').read()
        d = os.path.join(OUT, slug) if slug else OUT
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf-8').write(typo(page(key, meta, body)))
    # 404 + служебные файлы
    nf = page('home', {'title': 'Страница не найдена | Шолпан Баймульдинова', 'description': 'Страница не найдена.'},
              '<section class="page-head"><div class="wrap"><h1>Страница не найдена</h1><p class="lead" style="margin-top:20px">Возможно, ссылка устарела. Перейдите на главную или выберите раздел в меню.</p><div class="actions" style="margin-top:28px"><a class="btn" href="{{href:home}}">На главную</a><a class="btn ghost" href="{{href:contact}}">Связаться</a></div></div></section>')
    if not REL:
        open(os.path.join(OUT, '404.html'), 'w', encoding='utf-8').write(nf)
        robots = 'User-agent: *\nAllow: /\n'
        if SITE_URL:
            robots += f'Sitemap: {SITE_URL}/sitemap.xml\n'
            urls = ''.join(f'<url><loc>{SITE_URL}/{(s + "/") if s else ""}</loc></url>' for s, _ in PAGES.values())
            open(os.path.join(OUT, 'sitemap.xml'), 'w').write(
                f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
        open(os.path.join(OUT, 'robots.txt'), 'w').write(robots)
    print('built', OUT)


def single():
    """Один самодостаточный HTML-файл: все страницы, стили, скрипты и изображения внутри."""
    import base64
    secs, dialog = [], ''
    for key in PAGES:
        src = open(os.path.join(ROOT, 'src', 'pages', key + '.html'), encoding='utf-8').read()
        first, body = src.split('\n', 1)
        meta = json.loads(first.strip()[4:-3])
        if meta.get('dialog'):
            dialog = open(os.path.join(ROOT, 'src', 'partials', 'dialog.html'), encoding='utf-8').read()
        body = re.sub(r'<script type="module">.*?</script>', '', body, flags=re.S)
        secs.append(f'<div data-route="{key}" data-title="{meta["title"]}"{"" if key == "home" else " hidden"}>\n{resolve(body, key)}\n</div>')
    home = page('home', {'title': 'Шолпан Баймульдинова, SPHR(i), Associate CIPD — HR Advisory',
                         'description': 'Шолпан Баймульдинова, SPHR(i), Associate CIPD — независимые HR-консультации по трудовым отношениям в Казахстане и МФЦА, HR-стратегии и управлению персоналом.',
                         'dialog': dialog}, '@@MAIN@@')
    html = home.replace('@@MAIN@@', '\n'.join(secs))
    html = html.replace('data-page="home"', 'data-page="' + ' '.join(PAGES) + '" data-single="1"')
    html = html.replace(' aria-current=page', '')
    # встраиваем CSS и JS
    css = open(os.path.join(ROOT, 'assets/css/site.css'), encoding='utf-8').read()
    html = html.replace('<link rel="stylesheet" href="assets/css/site.css">', '<style>\n' + css + '\n</style>')
    for js in ('data.js', 'site.js'):
        code = open(os.path.join(ROOT, 'assets/js', js), encoding='utf-8').read()
        html = html.replace(f'<script src="assets/js/{js}"></script>', '<script>\n' + code + '\n</script>')
    # изображения как data: URI (фото — одной версией)
    html = re.sub(r'\s*<source [^>]*>', '', html)
    html = re.sub(r' srcset="[^"]*" sizes="[^"]*"', '', html)
    html = html.replace('assets/img/portrait.jpg', 'assets/img/portrait.webp').replace('assets/img/portrait-cut.png', 'assets/img/portrait-cut.webp')
    mime = {'png': 'image/png', 'webp': 'image/webp', 'svg': 'image/svg+xml', 'jpg': 'image/jpeg'}
    def data_uri(m):
        f = m.group(1)
        b = open(os.path.join(ROOT, 'assets/img', f), 'rb').read()
        return f'data:{mime[f.rsplit(".", 1)[1]]};base64,' + base64.b64encode(b).decode()
    html = re.sub(r'<link rel="preload"[^>]*>\n?', '', html)
    html = re.sub(r'assets/img/([\w.-]+)', data_uri, html)
    assert 'assets/' not in html, re.findall(r'.{40}assets/.{40}', html)[:3]
    out = os.path.join(ROOT, 'sholpan-site-preview.html')
    open(out, 'w', encoding='utf-8').write(typo(html))
    print('built', out, len(html) // 1024, 'KB')


if __name__ == '__main__':
    single() if SINGLE else main()
