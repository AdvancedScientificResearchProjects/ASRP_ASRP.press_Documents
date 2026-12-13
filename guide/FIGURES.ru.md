# Рисунки

[English version](FIGURES.md) · [README](../README.ru.md) · [Каталог](CATALOG.ru.md)

Каждое изображение репозитория на теге `pre-showcase-2026-12` доступно отсюда. Числа вычислены (`git ls-tree` на теге): SVG — 0, растровых изображений — 24. В прежнем README не было изображений, кроме четырёх значков shields.io; новый README их сохраняет.

## Нарисовано для README

Собирает `tools/showcase/build_pages.py` из файлов репозитория в палитре витрины ASRP (`tools/showcase/showcase_svg.py`); каждый рисунок проходит SVG-аудит ASRP Agents Hierarchy (`audit_svg`, колонка 830 px, текст не меньше 9 px).

| Рисунок | Что показывает | Данные | Где |
|---|---|---|---|
| `guide/figures/clippings-wall.en.svg · guide/figures/clippings-wall.ru.svg` | Каждый материал на своей дате и в своём издании; форма отметки — состояние ссылки | `press-mentions/*/meta.yaml` | README |
| `guide/figures/what-is-kept.en.svg · guide/figures/what-is-kept.ru.svg` | Для всех материалов: ссылка, текст или только метаданные, переводы, изображения, запись знаний | piece folders, `knowledge/documents/` | README |
| `guide/figures/what-it-rests-on.en.svg · guide/figures/what-it-rests-on.ru.svg` | Выводы по тому, на что опирается каждый; уровни доказательства; утверждения хаба | `knowledge/findings/`, `knowledge/sources.yaml`, `knowledge/claims.yaml` | README |

## Изображения, сохранённые вместе с материалами (не перерисованы, не встроены)

Фотографии со страниц оригинальных статей, по папке на изображение с `meta.yaml` (описание написано ИИ). Они принадлежат своим изданиям.

| Папка | Файлов | Что это |
|---|---:|---|
| `press-mentions/*/images/image-*/` | 24 | фотографии из материалов (8) |

![Каждый материал на своей дате и в своём издании; форма отметки — состояние ссылки](figures/clippings-wall.ru.svg)

![Для всех материалов: ссылка, текст или только метаданные, переводы, изображения, запись знаний](figures/what-is-kept.ru.svg)

![Выводы по тому, на что опирается каждый; уровни доказательства; утверждения хаба](figures/what-it-rests-on.ru.svg)
