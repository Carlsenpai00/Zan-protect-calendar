# Сайт digital-lawyer.kz

Лендинг Шехерезады Құралбек, судебного юриста для бизнеса и инвесторов.
Стиль «Досье» по брендбуку версии 3 (декабрь 2026). Статика без зависимостей.

## Как править

Страницы `index.html`, `kz/index.html` и `en/index.html` собираются из `src/`. Руками их не правим.

| Что поменять | Где |
| --- | --- |
| Русские тексты | `src/ru.json` |
| Казахские тексты | `src/kk.json` |
| Английские тексты | `src/en.json` |
| Ссылки, отзывы, счётчики | `src/site.json` |
| Исследования | `src/research/*.md`; полный текст исследования дословно из PDF в `src/research/p2p-953.text.html`, схемы в `issledovaniya/p2p-953/fig/`; переводы в `p2p-953.text.kk.html` и `p2p-953.text.en.html`, их схемы рисует `src/figures.py`; страницы на трёх языках и поисковые заголовки собирает `src/research.py` |
| Разметка блоков | `src/build.py` |
| Стили | `assets/css/site.css` |
| Политика и условия | `privacy.html`, `terms.html` (без сборки) |

После правки, в том числе стилей и скрипта:

```powershell
python src/build.py
```

### Отзывы

В `src/site.json`, поле `reviews`. Только реальные отзывы из 2ГИС, без правок
и с согласия авторов. Пока список пуст, остаются вопросы и строка с оценкой и ссылкой на 2ГИС.

```json
"reviews": [{"name": "Имя Ф.", "date": "01.12.2026", "text": "Текст отзыва"}]
```

### Второе фото

Снимок для «Обо мне» лежит в `images/about.webp` (4:3), путь записан в `about_photo`
в `src/site.json`. Если путь пустой, блок остаётся без фото.

### Аналитика

Впишите номер в `metrika_id` (Яндекс Метрика) или `ga_id` (Google Analytics)
и пересоберите сайт. Появится запрос согласия, счётчик загрузится только после него.

Цели: `whatsapp_click`, `phone_click`, `form_submit`, `instagram_click`,
`threads_click`, `2gis_click`.

Ссылки для шапок соцсетей:

- `https://digital-lawyer.kz/?utm_source=instagram&utm_medium=bio`
- `https://digital-lawyer.kz/?utm_source=threads&utm_medium=bio`

Метка попадает и в текст заявки, строкой «Источник».

### Поисковики

Файлы `google6b77e04ebac262cc.html` и `yandex_d9ec7a27e12d8c34.html` подтверждают
права на сайт в Google Search Console и Яндекс Вебмастере. Не удалять: без них доступ пропадёт.

### Форма заявки

Сервера у формы нет: она собирает текст и открывает WhatsApp, клиент нажимает
«Отправить» сам.

## Запуск

```powershell
python -m http.server 5599 --directory landing-shakherezada
```

В `.claude/launch.json` сервер записан как `shakh-landing`.

## Деплой

Railway, Root Directory = `landing-shakherezada`. `Dockerfile` поднимает Caddy
на `$PORT`, папка `src/` в образ не попадает.

## Файлы

- `src/portrait-original.jpg`: исходный портрет. В `images/` лежат кадры из него,
  фон родной, серый.
- `assets/fonts/`: Inter и Lora Italic (лицензия OFL), свои копии вместо Google Fonts.
- `src/icons/`: Phosphor Icons, начертание Light (лицензия MIT).
