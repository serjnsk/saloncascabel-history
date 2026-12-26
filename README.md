# История сайтов

Разборы сайтов компании: запуск, рост, падение, попытки вернуть позиции.

| Сайт | Период | Что случилось |
|---|---|---|
| [saloncascabel.com](sites/saloncascabel/README.md) | 2022–2026 | обвал 08.07.2025, Core Update |
| [directline.pro/connect](sites/directline-connect/README.md) | 2025–2026 | обвал 21.08.2026, Spam Update |

## Как устроено

```
sites/<сайт>/      тексты docs/, данные data/, графики assets/, главная home.html, настройки site.py
web/               общее оформление и страница сравнения home.html
scripts/           общий сборщик
```

## Собрать

```bash
pip install markdown-it-py
python scripts/build_site.py
```

Готовый сайт появится в `_site/`. Сборщик заодно проверяет ссылки.

## Добавить сайт

1. Скопировать структуру `sites/directline-connect/`.
2. Заполнить `site.py`: название, разделы, описания картинок. Если есть ряд по датам, вернуть его из `charts()` — получится интерактивный график, пример в `sites/saloncascabel/site.py`.
3. Добавить столбец в `web/home.html` и строку в таблицу выше.

Имена заменены ролями, суммы скрыты. Опубликовать: `sh scripts/publish_site.sh`.

Сайт: https://serjnsk.github.io/saloncascabel-history/
