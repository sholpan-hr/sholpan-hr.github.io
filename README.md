# Сайт «Шолпан Баймульдинова · HR Advisory»

Статический многостраничный сайт без фреймворков: HTML + CSS + JavaScript.

## Страницы

| URL | Файл-источник |
|---|---|
| `/` | `src/pages/home.html` |
| `/consultations/` | `src/pages/consultations.html` |
| `/store/` | `src/pages/store.html` |
| `/training/` | `src/pages/training.html` |
| `/business/` | `src/pages/business.html` |
| `/about/` | `src/pages/about.html` |
| `/contact/` | `src/pages/contact.html` — контакты |
| `/book/` | `src/pages/book.html` — запись на консультацию (форма) |

Шапка, меню и подвал общие — они формируются в `build.py`.

## Сборка

```bash
python3 build.py
```
Результат — папка `dist/` с чистыми адресами (`/consultations/` и т. д.), `404.html` и `robots.txt`. Ее можно загрузить на любой статический хостинг: Netlify, Vercel, GitHub Pages, Cloudflare Pages или обычный веб-сервер.

Когда будет известен домен, соберите сайт с ним, чтобы добавить canonical, og:url и `sitemap.xml`:
```bash
SITE_URL=https://ваш-домен.kz python3 build.py
```

Если сайт лежит не в корне домена, а в папке (например, GitHub Pages проекта: `имя.github.io/sholpan-site/`), укажите эту папку:
```bash
SITE_URL=https://имя.github.io/sholpan-site BASE_PATH=/sholpan-site python3 build.py
```

Версия для просмотра без сервера (ссылки вида `../store/index.html`) собирается командой:
```bash
python3 build.py --relative
```
Результат — папка `preview/`, открывайте `preview/index.html`. Она работает, только если распакован весь архив: страница подгружает соседние файлы.

**Один файл для просмотра где угодно** — на телефоне, в мессенджере, без распаковки:
```bash
python3 build.py --single
```
Результат — `sholpan-site-preview.html`: все 8 страниц, стили, скрипты и изображения внутри одного файла, переходы по меню работают. Для размещения в интернете используйте `dist/`, а не этот файл.

## Где менять контент

- **Консультации и GoodHR Store** — `assets/js/data.js`. Каталоги, фильтры, окна с подробностями и выпадающий список в форме строятся из этого файла.
- **Обучение и Бизнесу** — тексты и цены написаны прямо в `src/pages/training.html` и `src/pages/business.html`, чтобы их видели поисковики. Если меняете цену, поменяйте ее и в `data.js`: оттуда берутся названия услуг для формы записи.
- **Фото** — портрет без фона: `assets/img/portrait-cut.webp` / `.png` (1100 px) и `portrait-cut-sm.*` (640 px) для главной и «Обо мне». Исходное фото с фоном — `portrait.jpg` / `.webp` (используется для `og.jpg`). Вырезанный портрет рассчитан на светлый фон.
- **Логотипы GoodHR** — `assets/img/goodhr-circle.png` (круглый), `goodhr-mark-*.png` (знак без круга: синий, золотой и белый варианты).
- **Стили** — `assets/css/site.css`: палитра в `:root` (#FFFFFF, #F5F7FA, #0A1D40, золото #D4A83E только для акцентов, текст #161B24); единственный шрифт — Manrope (Google Fonts).

## Форма записи

Серверная отправка не подключена. Форма собирает текст сообщения и предлагает отправить его через выбранный канал: по e-mail (письмо уже заполнено), в Telegram или Instagram (текст копируется в буфер обмена). Сайт никогда не сообщает, что сообщение отправлено.
При переходе из каталога (`/book/?s=<id услуги>` или `?topic=store|training|business`) услуга и направление подставляются в форму сами.
