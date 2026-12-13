# Рисунки

[English version](FIGURES.md) · [README](../README.ru.md) · [Каталог](CATALOG.ru.md)

Каждое изображение репозитория на теге `pre-showcase-2026-12` доступно отсюда. Числа вычислены (`git ls-tree` на теге): SVG — 0, растровых изображений — 24. В прежнем README не было изображений, кроме четырёх значков shields.io; новый README их сохраняет.

## Нарисовано для README

Собирает `tools/showcase/build_pages.py` из файлов репозитория в палитре витрины ASRP (`tools/showcase/showcase_svg.py`); каждый рисунок проходит SVG-аудит ASRP Agents Hierarchy (`audit_svg`, колонка 830 px, текст не меньше 9 px).

- `guide/figures/clippings-wall.en.svg · guide/figures/clippings-wall.ru.svg`: Каждый материал на своей дате и в своём издании; форма отметки — состояние ссылки.
  Данные: `press-mentions/*/meta.yaml`. Где: README. Вариант для телефона: `guide/figures/phone/clippings-wall-mobile.en.svg · guide/figures/phone/clippings-wall-mobile.ru.svg`.
- `guide/figures/what-is-kept.en.svg · guide/figures/what-is-kept.ru.svg`: Для всех материалов: ссылка, текст или только метаданные, переводы, изображения, запись знаний.
  Данные: piece folders, `knowledge/documents/`. Где: README. Вариант для телефона: `guide/figures/phone/what-is-kept-mobile.en.svg · guide/figures/phone/what-is-kept-mobile.ru.svg`.
- `guide/figures/what-it-rests-on.en.svg · guide/figures/what-it-rests-on.ru.svg`: Выводы по тому, на что опирается каждый; уровни доказательства; утверждения хаба.
  Данные: `knowledge/findings/`, `knowledge/sources.yaml`, `knowledge/claims.yaml`. Где: README. Вариант для телефона: `guide/figures/phone/what-it-rests-on-mobile.en.svg · guide/figures/phone/what-it-rests-on-mobile.ru.svg`.

## На телефоне

У каждого рисунка выше есть портретный двойник в `guide/figures/phone/`: его рисует тот же генератор по тем же данным для узкого экрана (ширина 480 единиц, текст не меньше 12 px при показе шириной 390 px). Страницы показывают его через `<picture>` на экранах до 600 px; под каждым рисунком свёрнутый блок даёт его описание текстом (`tools/showcase/mobile_pictures.py`). Что проверить на настоящем телефоне: [qa/PHONE_CHECK.ru.md](qa/PHONE_CHECK.ru.md); автоматический отчёт по ширине телефона: [qa/mobile_audit.md](qa/mobile_audit.md).

## Изображения, сохранённые вместе с материалами (не перерисованы, не встроены)

Фотографии со страниц оригинальных статей, по папке на изображение с `meta.yaml` (описание написано ИИ). Они принадлежат своим изданиям.

- `press-mentions/*/images/image-*/`: файлов — 24, фотографии из материалов (8).

<picture><source media="(max-width: 600px)" srcset="figures/phone/clippings-wall-mobile.ru.svg"><img src="figures/clippings-wall.ru.svg" alt="Каждый материал на своей дате и в своём издании; форма отметки — состояние ссылки"></picture>

<details><summary>Описание рисунка</summary>

Материалов: 34, с 2021-08-10 по 2025-06-20. Одна отметка — один материал, одна строка — одно издание. Отметка стоит на дате материала, её форма — состояние ссылки. Материалов по изданиям: samara.aif.ru 7, tproger.ru 7, mospravda.ru 3, 1prime.ru 2, digital-report.ru 2, argumenti.ru 1, get-investor.ru 1, kp.ru 1, postnews.ru 1, qje.su 1, rzd-partner.ru 1, severpost.ru 1, РИА Новости 1, издание не подтверждено 5. Материалов по годам: 2021 7, 2022 7, 2023 13, 2024 6, 2025 1. Ссылка на оригинал: жива: оригинал найден и открывается (24); оригинал не найден (5); ещё не проверена (5).

</details>

<picture><source media="(max-width: 600px)" srcset="figures/phone/what-is-kept-mobile.ru.svg"><img src="figures/what-is-kept.ru.svg" alt="Для всех материалов: ссылка, текст или только метаданные, переводы, изображения, запись знаний"></picture>

<details><summary>Описание рисунка</summary>

Каждая полоса — все материалы (34). Числа — материалы, если не сказано иное. Ссылка на оригинал: 24 жива, 5 не найдена, 5 ещё не проверена. Текст в архиве: 28 русский текст сохранён, 6 только метаданные и ссылка (авторское право). Машинные переводы на EN, ES, DE: 23 переведено, 5 только русский, 6 нет текста. Изображения со страницы оригинала: 8 с изображениями, 26 без изображений, всего изображений: 24. Запись в уголке знаний: 28 есть запись, 6 нет текста для разбора.

</details>

<picture><source media="(max-width: 600px)" srcset="figures/phone/what-it-rests-on-mobile.ru.svg"><img src="figures/what-it-rests-on.ru.svg" alt="Выводы по тому, на что опирается каждый; уровни доказательства; утверждения хаба"></picture>

<details><summary>Описание рисунка</summary>

Выводов: 822, записаны по материалам (28) в уголке знаний (knowledge/findings/). На что опирается каждый вывод: только собственные слова материала 503; безымянные источники: «учёные говорят» 114; названный человек, организация или работа без ссылки 112; напечатанная ссылка: название, адрес или DOI 84; смесь перечисленного 9. Сила доказательства тех же выводов: E0 только заявлено: 630, E1 есть документ, данных нет: 192, E2, E3, E4: 0. Утверждения хаба: о корпусе в целом (knowledge/claims.yaml): 29 держатся в этой формулировке, 19 открыты: проверка нашла только более узкую.

</details>
