<a id="top"></a>

<p align="center">
  <a href="https://rnsnwk-afk.github.io/photo-batch/"><picture><source media="(max-width: 576px) and (prefers-color-scheme: light)" srcset="docs/look/compact-light.svg"><source media="(max-width: 576px)" srcset="docs/look/compact.svg"><source media="(prefers-color-scheme: light)" srcset="docs/look/cover-light.svg"><img src="docs/look/cover.svg" alt="Фото пачкой. Пакетная обработка снимков" width="100%"></picture></a>
</p>

<p align="center">
  <a href="#start"><img src="docs/look/open.svg" alt="Установка" height="42"></a> &nbsp;
  <a href="#usage"><img src="docs/look/start.svg" alt="Примеры" height="42"></a> &nbsp;
  <a href="#more"><img src="docs/look/all.svg" alt="Другие скрипты" height="42"></a>
</p>

<p align="center">
  <strong>Готовит целую папку фотографий к сайту или магазину: размер, формат, водяной знак, вес файла.</strong>
</p>

<p align="center">
  <a href="https://github.com/rnsnwk-afk/photo-batch/actions/workflows/tests.yml"><img src="https://github.com/rnsnwk-afk/photo-batch/actions/workflows/tests.yml/badge.svg" alt="Тесты"></a>
  <img src="https://img.shields.io/badge/Python-3776AB?logo=python&amp;logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Pillow-775cb8" alt="Pillow">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-lightgrey" alt="MIT"></a>
</p>

<p align="center">
  <picture><source media="(prefers-color-scheme: light)" srcset="docs/look/flow-light.svg"><img src="docs/look/flow.svg" alt="Выбери папку · Задай размер · Сохрани копии" width="100%"></picture>
</p>

<a id="demo"></a>

<p align="center">
  <img width="100%" src="docs/screen.webp" alt="Три исходных фото и три готовых квадратных с водяным знаком">
</p>

## <a><img src="docs/look/star.svg" width="34" alt="" align="absmiddle"></a>&nbsp; Что умеет

- **Размер:** вписать, обрезать по центру или добавить поля нужного цвета.
- **Формат** WebP, JPG или PNG.
- **Предел веса.** `--max-kb 200` сам подберёт лучшее качество, которое укладывается.
- **Водяной знак** текстом или логотипом: место, размер, прозрачность.
- **Фото с телефона** не ложатся набок, а место съёмки и модель телефона из файлов убираются.
- **Исходники не меняются,** битый файл не останавливает остальные.

<a id="start"></a>

## <a><img src="docs/look/terminal.svg" width="34" alt="" align="absmiddle"></a>&nbsp; Установка

<p align="center">
  <picture><source media="(prefers-color-scheme: light)" srcset="docs/look/terminal-light.svg"><img src="docs/look/terminal.svg" alt="Как склонировать репозиторий" width="100%"></picture>
</p>

Нужен Python 3.12 или новее.

```bash
git clone https://github.com/rnsnwk-afk/photo-batch
cd photo-batch
pip install -r requirements.txt
```

<a id="usage"></a>

## <a><img src="docs/look/keys.svg" width="34" alt="" align="absmiddle"></a>&nbsp; Как пользоваться

```bash
python photobatch.py фото --size 1600x
python photobatch.py товары --size 1000x1000 --mode pad --format jpg --max-kb 200
python photobatch.py фото --logo logo.png --place center --opacity 40 --rename товар-{n}
```

Готовое складывается в папку рядом, с припиской «-готово». Все настройки: `python photobatch.py --help`.

## <a><img src="docs/look/check.svg" width="34" alt="" align="absmiddle"></a>&nbsp; Тесты

```bash
python -m unittest discover -s tests
```

Лицензия MIT.

<p align="center">
  <img src="docs/look/line.svg" alt="" width="100%">
</p>

<details>

<summary><strong>Статистика проекта</strong></summary>

<p align="center">
  <a href="https://github.com/rnsnwk-afk/photo-batch/commits/main"><img src="https://img.shields.io/github/last-commit/rnsnwk-afk/photo-batch?style=flat&amp;color=ed7792" alt="Последний коммит"></a>
  <a href="https://github.com/rnsnwk-afk/photo-batch/stargazers"><img src="https://img.shields.io/github/stars/rnsnwk-afk/photo-batch?style=flat&amp;color=ed7792" alt="Звёзды"></a>
  <a href="https://github.com/rnsnwk-afk/photo-batch/forks"><img src="https://img.shields.io/github/forks/rnsnwk-afk/photo-batch?style=flat&amp;color=ed7792" alt="Форки"></a>
  <a href="https://github.com/rnsnwk-afk/photo-batch/issues"><img src="https://img.shields.io/github/issues/rnsnwk-afk/photo-batch?style=flat&amp;color=ed7792" alt="Открытые задачи"></a>
  <a href="https://github.com/rnsnwk-afk/photo-batch/"><img src="https://img.shields.io/github/repo-size/rnsnwk-afk/photo-batch?style=flat&amp;color=ed7792" alt="Размер репозитория"></a>
</p>

<p align="center">
  <a href="https://github.com/rnsnwk-afk/photo-batch/graphs/contributors"><picture><source media="(prefers-color-scheme: light)" srcset="docs/showcase/chart-light.svg"><img src="docs/showcase/chart.svg" alt="Языки и коммиты проекта" width="100%"></picture></a>
</p>

<p align="center">
  <a href="https://github.com/rnsnwk-afk/photo-batch/commits/main/"><picture><source media="(prefers-color-scheme: light)" srcset="docs/showcase/events-light.svg"><img src="docs/showcase/events.svg" alt="Коммиты за 30 дней" width="100%"></picture></a>
</p>

<p align="center">
  <a href="https://github.com/rnsnwk-afk/photo-batch/commits/main/"><picture><source media="(prefers-color-scheme: light)" srcset="docs/showcase/grid-light.svg"><img src="docs/showcase/grid.svg" alt="Календарь коммитов" width="100%"></picture></a>
</p>

<p align="center">
  <sub>Графики на 23.12.2026 · <a href="docs/showcase/">Галерея оформления</a></sub>
</p>

</details>

<a id="more"></a>

<h3 align="center">Другие скрипты</h3>

<p align="center">
  <a href="https://github.com/rnsnwk-afk/bank-report"><img src="docs/look/tile-bank-report.svg" alt="Отчёт по выписке" width="114"></a>
  <a href="https://github.com/rnsnwk-afk/table-cleaner"><img src="docs/look/tile-table-cleaner.svg" alt="Чистые таблицы" width="114"></a>
  <a href="https://github.com/rnsnwk-afk/invoice-maker"><img src="docs/look/tile-invoice-maker.svg" alt="Счета и акты" width="114"></a>
  <a href="https://github.com/rnsnwk-afk/backup-keeper"><img src="docs/look/tile-backup-keeper.svg" alt="Резервные копии" width="114"></a>
  <a href="https://github.com/rnsnwk-afk/site-checker"><img src="docs/look/tile-site-checker.svg" alt="Проверка сайта" width="114"></a>
  <a href="https://github.com/rnsnwk-afk/price-watch"><img src="docs/look/tile-price-watch.svg" alt="Слежение за ценами" width="114"></a>
  <a href="https://github.com/rnsnwk-afk/file-tidy"><img src="docs/look/tile-file-tidy.svg" alt="Порядок в папке" width="114"></a>
</p>

<p align="center">
  <a href="https://rnsnwk-afk.github.io/photo-batch/">Страница проекта</a> &nbsp;·&nbsp; <a href="https://rnsnwk-afk.github.io/rnsnwk-afk/?category=scripts#catalog">Скрипты</a> &nbsp;·&nbsp; <a href="https://github.com/rnsnwk-afk/photo-batch/discussions">Обсуждения</a> &nbsp;·&nbsp; <a href="https://github.com/rnsnwk-afk/photo-batch/releases/tag/showcase-2026.12">Скачать оформление</a>
</p>

<p align="center">
  <a href="https://github.com/rnsnwk-afk">Все проекты</a> · <a href="https://github.com/rnsnwk-afk/photo-batch/issues">Сообщить об ошибке</a> · <a href="LICENSE">MIT</a>
</p>

<p align="center">
  <a href="#top"><picture><source media="(prefers-color-scheme: light)" srcset="docs/look/footer-light.svg"><img src="docs/look/footer.svg" alt="Наверх" width="100%"></picture></a>
</p>
