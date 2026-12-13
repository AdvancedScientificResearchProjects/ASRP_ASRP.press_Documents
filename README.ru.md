# АРХИВ ПРЕССЫ ASRP

<!-- asrp.memory:passport -->
> **Passport / Паспорт:** `asrp.press` · status `active` · classification `PUBLIC` · mounted in [asrp.memory](https://github.com/AdvancedScientificResearchProjects/asrp.memory) at `sources/press` · machine-readable: [`metadata.yaml`](./metadata.yaml)

[English](README.md) · Русский

**Архив стороннего освещения ASRP (Advanced Scientific Research Projects) в прессе**

---

<div align="center">

| Репозиторий | Статус |
|-------------------------|----------------|
| `asrp.press` | АКТИВЕН |

**Организация:** Advanced Scientific Research Projects (ASRP)

[![ASRP](https://img.shields.io/badge/ASRP-Research-blue)](https://github.com/AdvancedScientificResearchProjects)
[![Language](https://img.shields.io/badge/Language-EN%2F%2FRU-brightgreen)]()
[![Mode](https://img.shields.io/badge/Mode-Hub-informational)]()
[![Status](https://img.shields.io/badge/Status-Active-success)]()

**Часть Экосистемы Advanced Scientific Research Projects (ASRP)**

</div>

---

**Навигация:** [Что это](#что-это) · [Найти материал](#найти-материал) · [Состояние](#состояние) · [Проверить утверждение](#проверить-утверждение) · [Структура](#структура) · [Безопасность](#безопасность) · [Экосистема ASRP](#экосистема-asrp) · [Контакты](#контакты) · [Как собрана эта страница](#как-собрана-эта-страница) · [Навигационный индекс](#навигационный-индекс)

**Путеводитель:** [Каталог всех материалов (34)](guide/CATALOG.ru.md) · [Рисунки](guide/FIGURES.ru.md) · [Виды уголка знаний](guide/knowledge/README.ru.md) · [Прежний README (архив)](archive/README_2026-12-12_pre-showcase.md)

## Что это

<a id="overview--обзор"></a>

Материалов в архиве: **34**. Это сторонняя пресса, где названы ASRP, её люди или её исследования, с 2021-08-10 по 2025-06-20, из подтверждённых изданий (13); для 5 материалов оригинальное издание не найдено. Здесь чужие слова, а не результаты ASRP. Каждое число на этой странице вычислено по файлам скриптом `tools/showcase/build_pages.py`; собственные числа прежнего README (29 записей, 2021–2024, июль 2026) сохранены ниже так, как он их написал.

<picture><source media="(max-width: 600px)" srcset="guide/figures/phone/clippings-wall-mobile.ru.svg"><img src="guide/figures/clippings-wall.ru.svg" alt="Каждый материал на своей дате и в своём издании"></picture>

<details><summary>Описание рисунка</summary>

Материалов: 34, с 2021-08-10 по 2025-06-20. Одна отметка — один материал, одна строка — одно издание. Отметка стоит на дате материала, её форма — состояние ссылки. Материалов по изданиям: samara.aif.ru 7, tproger.ru 7, mospravda.ru 3, 1prime.ru 2, digital-report.ru 2, argumenti.ru 1, get-investor.ru 1, kp.ru 1, postnews.ru 1, qje.su 1, rzd-partner.ru 1, severpost.ru 1, РИА Новости 1, издание не подтверждено 5. Материалов по годам: 2021 7, 2022 7, 2023 13, 2024 6, 2025 1. Ссылка на оригинал: жива: оригинал найден и открывается (24); оригинал не найден (5); ещё не проверена (5).

</details>

### Из прежнего README

Этот репозиторий — **архив прессы**: курируемая подборка стороннего освещения **ASRP** (Advanced Scientific Research Projects) в СМИ — упоминаний организации, её людей и её исследований (осознанные сновидения, сомнология, нейротехнологии), опубликованных во внешних изданиях в период с 2021 по 2024 год.

**Зачем существует этот репозиторий.** Ссылки в прессе гниют: издания реструктурируются, статьи снимают, сайты исчезают. Этот репозиторий сохраняет каждое упоминание полным текстом со структурированными метаданными — независимо от того, доступен ли ещё оригинальный URL. Русские оригиналы были восстановлены из дампа продакшен-БД `asrp.media` (2026-07-09), где упоминания кэшировались; затем проход веб-поиска (2026-07-10) разрешил и проверил URL оригинальных источников.

Архив — это обычный Markdown + YAML, рассчитанный на чтение и людьми, и ИИ-агентами (он используется как источник базой знаний `asrp.memory`). Это **не** экспериментальное исследование — здесь нет протоколов, результатов или разделов по дизайну экспериментов; центральным индексом служит реестр [`press-mentions/`](press-mentions/).

## Найти материал

<a id="press-mentions-registry--реестр-упоминаний-прессы"></a>

- [guide/CATALOG.ru.md](guide/CATALOG.ru.md): все материалы (34) по датам, с изданием, состоянием ссылки и тем, что хранит архив; собрано из `meta.yaml` каждого материала.
- [`press-mentions/README.md`](press-mentions/README.md): реестр, который ведётся вручную; материалов в нём: 29; новые папки вне реестра (5) есть в каталоге. Его `meta.yaml` ставит всем записям `unverified`; проверенный статус — в `meta.yaml` каждого материала.
- [`press-mentions/index.json`](press-mentions/index.json): машинный индекс, его пишет `scripts/build-index.mjs`; [`metadata.yaml`](metadata.yaml): паспорт репозитория.

**Полный реестр — каждая запись с названием, датой, оригинальным изданием, статусом и ссылками — находится в [`press-mentions/README.md`](press-mentions/README.md). Этот файл — центральный индекс архива. Машиночитаемый индекс — [`press-mentions/meta.yaml`](press-mentions/meta.yaml).**

## Состояние

<a id="status-breakdown--разбивка-по-статусам"></a>

| Что · откуда вычислено | Значение |
|---|---:|
| Материалы (папки в `press-mentions/` с `meta.yaml`)<br><sub>`press-mentions/*/meta.yaml`</sub> | 34 |
| Ссылка на оригинал: жива / не найдена / ещё не проверена<br><sub>поле `status:` в `meta.yaml` каждого материала</sub> | 24 / 5 / 5 |
| Русский текст сохранён (`article.ru.md`)<br><sub>файлы в папке материала</sub> | 28 |
| Только метаданные и ссылка (авторское право)<br><sub>материалы без `article.ru.md`</sub> | 6 |
| Машинные переводы EN, ES, DE (`article.en/es/de.md`)<br><sub>файлы в папке материала</sub> | 23 |
| Материалы с изображениями<br><sub>папки `images/image-*`</sub> | 8 (24 — всего изображений) |
| Даты<br><sub>`date:`</sub> | 2021-08-10 – 2025-06-20 |
| Перечислены в реестре `press-mentions/meta.yaml`<br><sub>`entities` реестра</sub> | 29 |

Ещё не внесены в реестр: `mospravda-chatgpt-2023-02-08`, `ria-fazy-luny-2025-06-20`, `tproger-neurointerfaces-hr-2024-12-05`, `tproger-pet-projects-2024-03-25`, `tproger-vr-lucid-dreams-2024-12-09`.

<picture><source media="(max-width: 600px)" srcset="guide/figures/phone/what-is-kept-mobile.ru.svg"><img src="guide/figures/what-is-kept.ru.svg" alt="Что архив хранит о каждом материале"></picture>

<details><summary>Описание рисунка</summary>

Каждая полоса — все материалы (34). Числа — материалы, если не сказано иное. Ссылка на оригинал: 24 жива, 5 не найдена, 5 ещё не проверена. Текст в архиве: 28 русский текст сохранён, 6 только метаданные и ссылка (авторское право). Машинные переводы на EN, ES, DE: 23 переведено, 5 только русский, 6 нет текста. Изображения со страницы оригинала: 8 с изображениями, 26 без изображений, всего изображений: 24. Запись в уголке знаний: 28 есть запись, 6 нет текста для разбора.

</details>

### Разбивка по статусам в прежнем README

| Статус | Кол-во | Значение |
|---|---|---|
| **Живая — архивирована полным текстом** | 18 | Оригинальное издание найдено и доступно; полный текст и переводы сохранены |
| **Живая — только метаданные** | 6 | Подтверждена живой через URL от пользователя, архивирована как метаданные + ссылка (добавлено 2026-07-10) |
| **Не найдено веб-поиском** | 5 | Оригинал не удалось разрешить проходом веб-поиска 2026-07-10; статус оставлен честным |
| **Всего** | **29** | 2021–2024 / 2021–2024 |

**RU:** 24 подтверждено живых (18 с полным текстом, 6 — только метаданные) · 5 не найдено. Названия изданий и даты взяты из оригинальных статей; ничего не выдумано.

**Последнее обновление:** Июль 2026
**Статус:** Архив содержит 29 сторонних упоминаний в прессе (2021–2024); 24 подтверждены как живые, 5 не найдены веб-поиском; названия изданий и даты не выдуманы.

## Проверить утверждение

Уголок знаний (`knowledge/`) читает материалы как целое: что утверждает каждый, на что опирается утверждение и какие утверждения о корпусе в целом держатся. Вывод записывает, что говорит материал; это не результат ASRP и не проверенный факт.

| Что · откуда вычислено | Значение |
|---|---:|
| Материалы с записью документа<br><sub>`knowledge/documents/*.yaml`</sub> | 28 |
| Выводы: что говорит материал, по одному утверждению<br><sub>`knowledge/findings/*.yaml`</sub> | 822 |
| Статус записи proven / stated / open<br><sub>`record_status`; `proven` значит, что второй агент подтвердил: материал это говорит, а не что это верно</sub> | 411 / 259 / 152 |
| Уровень доказательства E0 / E1 / E2–E4<br><sub>`evidence_level`</sub> | 630 / 192 / 0 |
| Источники, на которые ссылаются материалы<br><sub>`knowledge/sources.yaml`</sub> | 184 (76 найдено, 20 вероятно, 88 не найдено) |
| Утверждения хаба о корпусе в целом<br><sub>`knowledge/claims.yaml`, `verification.semantic`</sub> | 48 (29 держатся в этой формулировке, 19 открыты) |

<picture><source media="(max-width: 600px)" srcset="guide/figures/phone/what-it-rests-on-mobile.ru.svg"><img src="guide/figures/what-it-rests-on.ru.svg" alt="На чём стоят утверждения прессы"></picture>

<details><summary>Описание рисунка</summary>

Выводов: 822, записаны по материалам (28) в уголке знаний (knowledge/findings/). На что опирается каждый вывод: только собственные слова материала 503; безымянные источники: «учёные говорят» 114; названный человек, организация или работа без ссылки 112; напечатанная ссылка: название, адрес или DOI 84; смесь перечисленного 9. Сила доказательства тех же выводов: E0 только заявлено: 630, E1 есть документ, данных нет: 192, E2, E3, E4: 0. Утверждения хаба: о корпусе в целом (knowledge/claims.yaml): 29 держатся в этой формулировке, 19 открыты: проверка нашла только более узкую.

</details>

Виды по материалам и утверждениям: [guide/knowledge/README.ru.md](guide/knowledge/README.ru.md) (собирает `tools/build_knowledge_views.py`). Записи: [`knowledge/README.md`](knowledge/README.md), [`knowledge/hub.md`](knowledge/hub.md), [`knowledge/claims.yaml`](knowledge/claims.yaml).

## Структура

<a id="structure--структура"></a>

```
asrp.press/
├── README.md                    # this file — archive overview (EN/RU)
├── metadata.yaml                # machine-readable point of truth
└── press-mentions/
    ├── README.md                # full registry: 29 entries, status breakdown, outlets
    ├── meta.yaml                # machine-readable index
    └── <slug>/                  # one folder per mention (29 total)
        ├── README.md            # short summary: title, date/outlet, source link, status, excerpt
        ├── meta.yaml            # structured metadata (title, date, outlet, url, status, tags, ...)
        ├── article.ru.md        # original article text (Russian)  — 23 entries
        ├── article.en.md        # LLM translation                  — 23 entries
        ├── article.es.md        # LLM translation                  — 23 entries
        ├── article.de.md        # LLM translation                  — 23 entries
        └── images/              # article images, where present (8 of 23 full-text entries)
            └── image-NN/
                ├── photo.<ext>  # downloaded image
                └── meta.yaml    # image metadata incl. AI-written description
```

**RU:** 23 записи содержат полный текст на 4 языках (русская версия — оригинал; EN/ES/DE — машинный перевод от 2026-07-10); остальные 6 (только метаданные) содержат только `README.md` + `meta.yaml`. Изображения скачаны из статей-источников и архивированы с ИИ-описанием метаданных для каждого изображения.

Сейчас: папок материалов 34, с `article.ru.md` — 28, с переводами EN/ES/DE — 23, с изображениями — 8. К дереву выше добавлены `knowledge/` (уголок знаний) и слой витрины `guide/`, `tools/`, `tests/`, `archive/`.

## Безопасность

<a id="security--безопасность"></a>

### Классификация данных

| Уровень | Доступ | Маркировка | Описание |
|----------------|-----------------|---------------------|----------------------|
| **ПУБЛИЧНЫЙ** | Открытый | ЗЕЛЁНЫЙ | Общая информация |
| **ИССЛЕДОВАТЕЛЬСКИЙ** | Только команда | ЖЁЛТЫЙ | Исследовательские данные |
| **ОГРАНИЧЕННЫЙ** | Основная команда | КРАСНЫЙ | Конфиденциальный анализ |
| **ВНУТРЕННИЙ** | Только директор | ЧЁРНЫЙ | Только обзор уровня директора |

> **Примечание:** All content in this archive is **PUBLIC** — it reproduces already-published third-party press. No private personal contact information of journalists or sources is stored beyond public bylines.
> Всё содержимое этого архива относится к уровню **ПУБЛИЧНЫЙ** — он воспроизводит уже опубликованную стороннюю прессу. Частная контактная информация журналистов или источников не хранится сверх публичных подписей (bylines).

Запросы на удаление и сообщения: [SECURITY.ru.md](SECURITY.ru.md).

## Экосистема ASRP

<a id="asrp-ecosystem--экосистема-asrp"></a>

<div align="center">

### Связанные репозитории

</div>

| Репозиторий | Направление | Ссылка |
|-------------------------|------------------------|---------------|
| **Архив прессы** | Архив прессы (этот репозиторий) | [Просмотр](https://github.com/AdvancedScientificResearchProjects/asrp.press) |
| **Исследование НАЯ** | Хаб исследований НАЯ | [Просмотр](https://github.com/AdvancedScientificResearchProjects/UAP_Reverse_Engineering_Study) |
| **Гиперболическое полевое с.-х. исследование** | Исследование влияния гиперболических полей на растения | [Просмотр](https://github.com/AdvancedScientificResearchProjects/Hyperbolic_Field_Agricultural_Study) |
| **Портфолио ASRP (публичное)** | Инженерное портфолио | [Просмотр](https://github.com/AdvancedScientificResearchProjects/asrp-portfolio-public) |

> **RU:** Внутри организации существуют и другие репозитории ASRP (исследования, хабы, базы знаний «второго мозга»); некоторые из них пока приватны и здесь не перечислены. Ни один приватный репозиторий не выдаётся за открытый.

<div align="center">

### Патентный портфель

</div>

> Этот пресс-архив **не** является объектом патентной заявки — это запись медийного освещения, а не интеллектуальная собственность. Таблица ниже приводит патенты-основания организации ASRP только для перекрёстной ссылки.

| Патент | Заявка | Ссылка |
|----------------|---------------------|---------------|
| **Фрактальная биомедицинская система** | KZ 2025/1095.1 | [Просмотр](https://github.com/denisbanchenko/Kazpatent_Fractal_Biomedical_System_Patent) |
| **ПНИР.искусство** | KZ 2025/0592.1 + PCT | [Просмотр](https://github.com/denisbanchenko/Kazpatent_Axionetic_Sensing_Reactions_Platform_in_Art_Patent) |
| **ПНИР.дрифт** | KZ 413554 | [Просмотр](https://github.com/denisbanchenko/Kazpatent_Advanced_Synchro_Resonance_Platform_For_Deep_Resonant_Patent) |
| **ГСП** | KZ 2025/1096.1 | [Просмотр](https://github.com/denisbanchenko/Kazpatent_Global_Forecasting_System_Patent) |
| **Биофотонная нейродиагностика** | KZ 2025/1097.1 | [Просмотр](https://github.com/denisbanchenko/Kazpatent_Biophotonic_Neurodiagnostic_System_Patent) |
| **Инспира-X** | KZ 2025/0914.1 | [Просмотр](https://github.com/denisbanchenko/Kazpatent_Inspira-X_Respiratory_Analysis_Patent) |
| **Система питания организма** | _ожидается_ | [Просмотр](https://github.com/denisbanchenko/Kazpatent_Body_Food_System_Patent) |

> **Примечание о статусе патентов:** Заявки являются предварительными/на рассмотрении, пока не выдан патент; статус патента не утверждается как подтверждённый.

Заявка — не выданный патент: в столбце «Заявка» — номера заявок, заявители — физические лица.

## Контакты

<a id="contact--контакты"></a>

<div align="center">

### Корпоративные контакты

</div>

| Поле | Значение |
|--------------|------------------|
| **Организация** | ТОО "Перспективные Научно-Исследовательские Разработки" / Advanced Scientific Research Projects LLP |
| **Страна** | Республика Казахстан |
| **Веб-сайт** | [asrp.tech](https://asrp.tech) |
| **Эл. почта** | info@asrp.tech |

| Цель | Контакт |
|---------------|------------------|
| **Общие вопросы** | info@asrp.tech |
| **Научное сотрудничество** | info@asrp.tech |
| **Безопасность** | info@asrp.tech |

> ⚠️ **Адрес:** Используйте только зарегистрированный адрес организации — не домашний адрес кого-либо из участников.

## Как собрана эта страница

Этот слой только добавляет файлы; материалы, записи и скрипты он не меняет. `python3 -I tools/showcase/verify_no_loss.py` доказывает, что все прочие файлы побайтно совпадают с тегом `pre-showcase-2026-12` (идентификаторы blob в git) и что прежний README лежит в [`archive/`](archive/) без изменений; каждая ссылка и каждая английская или русская половина каждой старой строки есть на этой странице или на её английском двойнике. Сборка: `python3 tools/showcase/build_pages.py` (страницы, рисунки, `guide/counts.json`) и `python3 tools/build_knowledge_views.py`. Тесты: `python3 -m unittest discover -s tests/showcase`. На телефоне каждый рисунок показывает свой портретный двойник и свёрнутое текстовое описание (`tools/showcase/mobile_pictures.py`); что проверить вручную: [guide/qa/PHONE_CHECK.ru.md](guide/qa/PHONE_CHECK.ru.md).

## Навигационный индекс

<a id="quick-navigation--быстрая-навигация"></a>
<a id="navigation-index--навигационный-индекс"></a>

Таблица разделов и индекс прежнего README (их якоря ведут в соответствующие разделы выше):

| Раздел | Описание | Статус |
|---|---|---|
| [Обзор](#overview--обзор) | Что это за архив и зачем он нужен | Определено |
| [Реестр упоминаний](#press-mentions-registry--реестр-упоминаний-прессы) | Центральный индекс всех 29 записей | Доступно |
| [Разбивка по статусам](#status-breakdown--разбивка-по-статусам) | Честность: 24 живых / 5 не найдено | Доступно |
| [Структура](#structure--структура) | Структура папок архива | Синхронизировано |
| [Безопасность](#security--безопасность) | Классификация данных | Определено |
| [Экосистема ASRP](#asrp-ecosystem--экосистема-asrp) | Связанные репозитории + патентный портфель | Определено |
| [Контакты](#contact--контакты) | Корпоративные контакты | Доступно |

[Обзор](#overview--обзор) · [Реестр упоминаний](#press-mentions-registry--реестр-упоминаний-прессы) · [Разбивка по статусам](#status-breakdown--разбивка-по-статусам) · [Структура](#structure--структура) · [Безопасность](#security--безопасность) · [Экосистема ASRP](#asrp-ecosystem--экосистема-asrp) · [Контакты](#contact--контакты)
