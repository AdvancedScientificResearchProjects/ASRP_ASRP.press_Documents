# ASRP PRESS ARCHIVE

<!-- asrp.memory:passport -->
> **Passport / Паспорт:** `asrp.press` · status `active` · classification `PUBLIC` · mounted in [asrp.memory](https://github.com/AdvancedScientificResearchProjects/asrp.memory) at `sources/press` · machine-readable: [`metadata.yaml`](./metadata.yaml)
# АРХИВ ПРЕССЫ ASRP

**Archive of third-party press coverage of ASRP (Advanced Scientific Research Projects)**
**Архив стороннего освещения ASRP (Advanced Scientific Research Projects) в прессе**

---

<div align="center">

| Repository / Репозиторий | Status / Статус |
|-------------------------|----------------|
| `asrp.press` | ACTIVE / АКТИВЕН |

**Organization / Организация:** Advanced Scientific Research Projects (ASRP)

[![ASRP](https://img.shields.io/badge/ASRP-Research-blue)](https://github.com/AdvancedScientificResearchProjects)
[![Language](https://img.shields.io/badge/Language-EN%2F%2FRU-brightgreen)]()
[![Mode](https://img.shields.io/badge/Mode-Hub-informational)]()
[![Status](https://img.shields.io/badge/Status-Active-success)]()

**Part of Advanced Scientific Research Projects (ASRP) Ecosystem / Часть Экосистемы Advanced Scientific Research Projects (ASRP)**

</div>

---

## QUICK NAVIGATION / БЫСТРАЯ НАВИГАЦИЯ

| Section / Раздел | Description / Описание | Status / Статус |
|---|---|---|
| [Overview / Обзор](#overview--обзор) | What this archive is and why it exists / Что это за архив и зачем он нужен | Defined / Определено |
| [Press Mentions Registry / Реестр упоминаний](#press-mentions-registry--реестр-упоминаний-прессы) | Central index of all 61 entries / Центральный индекс всех 61 записи | Available / Доступно |
| [Status Breakdown / Разбивка по статусам](#status-breakdown--разбивка-по-статусам) | 61 entries: 24 live / 5 not found / 5 unverified / 27 link only / 61 запись: 24 живых / 5 не найдено / 5 не подтверждено / 27 только ссылка | Available / Доступно |
| [Structure / Структура](#structure--структура) | Folder layout of the archive / Структура папок архива | In sync / Синхронизировано |
| [Security / Безопасность](#security--безопасность) | Data classification / Классификация данных | Defined / Определено |
| [ASRP Ecosystem / Экосистема ASRP](#asrp-ecosystem--экосистема-asrp) | Related repos + patent portfolio / Связанные репозитории + патентный портфель | Defined / Определено |
| [Contact / Контакты](#contact--контакты) | Corporate contact / Корпоративные контакты | Available / Доступно |

---

## OVERVIEW / ОБЗОР

### ENGLISH

This repository is a **press archive** — a curated record of third-party press coverage of **ASRP** (Advanced Scientific Research Projects): media mentions of the organization, its people, and its research (lucid dreaming, sleep science, neurotechnology) published by outside outlets between 2021 and 2026.

**Why this repo exists.** Press links rot: outlets restructure, articles get taken down, sites disappear. This repo preserves each mention as full text with structured metadata, independent of whether the original URL still loads. The Russian originals were recovered from an `asrp.media` production database dump (2026-07-09), where the mentions had been cached; a web-search pass (2026-07-10) then resolved and verified the original-source URLs.

The archive is plain Markdown + YAML, designed to be readable by both humans and AI agents (it is consumed as a source by the `asrp.memory` knowledge base). It is **not** an experimental study — there are no protocols, results, or experimental-design sections here; the [`press-mentions/`](press-mentions/) registry is the central index.

### РУССКИЙ

Этот репозиторий — **архив прессы**: курируемая подборка стороннего освещения **ASRP** (Advanced Scientific Research Projects) в СМИ — упоминаний организации, её людей и её исследований (осознанные сновидения, сомнология, нейротехнологии), опубликованных во внешних изданиях в период с 2021 по 2026 год.

**Зачем существует этот репозиторий.** Ссылки в прессе гниют: издания реструктурируются, статьи снимают, сайты исчезают. Этот репозиторий сохраняет каждое упоминание полным текстом со структурированными метаданными — независимо от того, доступен ли ещё оригинальный URL. Русские оригиналы были восстановлены из дампа продакшен-БД `asrp.media` (2026-07-09), где упоминания кэшировались; затем проход веб-поиска (2026-07-10) разрешил и проверил URL оригинальных источников.

Архив — это обычный Markdown + YAML, рассчитанный на чтение и людьми, и ИИ-агентами (он используется как источник базой знаний `asrp.memory`). Это **не** экспериментальное исследование — здесь нет протоколов, результатов или разделов по дизайну экспериментов; центральным индексом служит реестр [`press-mentions/`](press-mentions/).

---

## PRESS MENTIONS REGISTRY / РЕЕСТР УПОМИНАНИЙ ПРЕССЫ

**EN / RU:** The full registry — every entry with its title, date, original outlet, status, and links — lives in [`press-mentions/README.md`](press-mentions/README.md). That file is the central index for this archive. The machine-readable index is [`press-mentions/meta.yaml`](press-mentions/meta.yaml).

**Полный реестр — каждая запись с названием, датой, оригинальным изданием, статусом и ссылками — находится в [`press-mentions/README.md`](press-mentions/README.md). Этот файл — центральный индекс архива. Машиночитаемый индекс — [`press-mentions/meta.yaml`](press-mentions/meta.yaml).**

---

## STATUS BREAKDOWN / РАЗБИВКА ПО СТАТУСАМ

| Status / Статус | Count / Кол-во | Meaning / Значение |
|---|---|---|
| **Live — full text archived / Живая — архивирована полным текстом** | 18 | Original outlet found and loads; full text + translations preserved / Оригинальное издание найдено и доступно; полный текст и переводы сохранены |
| **Live — metadata only / Живая — только метаданные** | 6 | Confirmed live via user-supplied URL, archived as metadata + link (added 2026-07-10) / Подтверждена живой через URL от пользователя, архивирована как метаданные + ссылка (добавлено 2026-07-10) |
| **Not found by web search / Не найдено веб-поиском** | 5 | Original could not be resolved by the 2026-07-10 web-search pass; kept honest / Оригинал не удалось разрешить проходом веб-поиска 2026-07-10; статус оставлен честным |
| **Unverified — Russian text only / Не подтверждена — только русский текст** | 5 | Added 2026-12-11; text archived, original page not matched by a text comparison / Добавлено 2026-12-11; текст в архиве, оригинальная страница не сверена по тексту |
| **Link only / Только ссылка** | 27 | Added 2026-12-14; title, date, outlet, links and short quotes, no full text; 18 are ASRP's own publications, 6 could not be re-fetched by the second check / Добавлено 2026-12-14; заголовок, дата, издание, ссылки и короткие цитаты, без полного текста; 18 — собственные публикации ASRP, 6 не удалось повторно скачать при второй проверке |
| **Total / Всего** | **61** | 2021–2026 / 2021–2026 |

**EN:** Of the original 29: 24 confirmed live (18 with full text, 6 metadata-only) · 5 not found. Outlet names and dates are taken from the original articles; none are invented.
**RU:** Из исходных 29: 24 подтверждено живых (18 с полным текстом, 6 — только метаданные) · 5 не найдено. Названия изданий и даты взяты из оригинальных статей; ничего не выдумано.

---

## STRUCTURE / СТРУКТУРА

```
asrp.press/
├── README.md                    # this file — archive overview (EN/RU)
├── metadata.yaml                # machine-readable point of truth
└── press-mentions/
    ├── README.md                # full registry: 61 entries, status breakdown, outlets
    ├── meta.yaml                # machine-readable index
    └── <slug>/                  # one folder per mention (61 total)
        ├── README.md            # short summary: title, date/outlet, source link, status, excerpt
        ├── meta.yaml            # structured metadata (title, date, outlet, url, status, tags, ...)
        ├── article.ru.md        # original article text (Russian)  — 28 entries
        ├── article.en.md        # LLM translation                  — 23 entries
        ├── article.es.md        # LLM translation                  — 23 entries
        ├── article.de.md        # LLM translation                  — 23 entries
        └── images/              # article images, where present (8 of 23 full-text entries)
            └── image-NN/
                ├── photo.<ext>  # downloaded image
                └── meta.yaml    # image metadata incl. AI-written description
```

**EN:** 23 entries carry full text in 4 languages (the Russian body is the original; EN/ES/DE are LLM translations dated 2026-07-10); the other 6 (metadata-only) carry `README.md` + `meta.yaml` only. Images were downloaded from the source articles and archived with AI-described metadata per image.
**RU:** 23 записи содержат полный текст на 4 языках (русская версия — оригинал; EN/ES/DE — машинный перевод от 2026-07-10); остальные 6 (только метаданные) содержат только `README.md` + `meta.yaml`. Изображения скачаны из статей-источников и архивированы с ИИ-описанием метаданных для каждого изображения.

---

## SECURITY / БЕЗОПАСНОСТЬ

### Data Classification / Классификация данных

| Level / Уровень | Access / Доступ | Marking / Маркировка | Description / Описание |
|----------------|-----------------|---------------------|----------------------|
| **PUBLIC / ПУБЛИЧНЫЙ** | Open / Открытый | GREEN / ЗЕЛЁНЫЙ | General information / Общая информация |
| **RESEARCH / ИССЛЕДОВАТЕЛЬСКИЙ** | Team Only / Только команда | YELLOW / ЖЁЛТЫЙ | Research data / Исследовательские данные |
| **RESTRICTED / ОГРАНИЧЕННЫЙ** | Core Team / Основная команда | RED / КРАСНЫЙ | Sensitive analysis / Конфиденциальный анализ |
| **INTERNAL / ВНУТРЕННИЙ** | Director Only / Только директор | BLACK / ЧЁРНЫЙ | Director-level review only / Только обзор уровня директора |

> **Note / Примечание:** All content in this archive is **PUBLIC** — it reproduces already-published third-party press. No private personal contact information of journalists or sources is stored beyond public bylines.
> Всё содержимое этого архива относится к уровню **ПУБЛИЧНЫЙ** — он воспроизводит уже опубликованную стороннюю прессу. Частная контактная информация журналистов или источников не хранится сверх публичных подписей (bylines).

---

## ASRP ECOSYSTEM / ЭКОСИСТЕМА ASRP

<div align="center">

### Related Repositories / Связанные репозитории

</div>

| Repository / Репозиторий | Direction / Направление | Link / Ссылка |
|-------------------------|------------------------|---------------|
| **asrp.press / Архив прессы** | Press archive (this repo) / Архив прессы (этот репозиторий) | [View / Просмотр](https://github.com/AdvancedScientificResearchProjects/asrp.press) |
| **UAP Reverse Engineering Study / Исследование НАЯ** | UAP research hub / Хаб исследований НАЯ | [View / Просмотр](https://github.com/AdvancedScientificResearchProjects/UAP_Reverse_Engineering_Study) |
| **Hyperbolic Field Agricultural Study / Гиперболическое полевое с.-х. исследование** | Hyperbolic-field plant & seed study / Исследование влияния гиперболических полей на растения | [View / Просмотр](https://github.com/AdvancedScientificResearchProjects/Hyperbolic_Field_Agricultural_Study) |
| **ASRP Portfolio (Public) / Портфолио ASRP (публичное)** | Engineering portfolio / Инженерное портфолио | [View / Просмотр](https://github.com/AdvancedScientificResearchProjects/asrp-portfolio-public) |

> **EN:** Additional ASRP repositories (research studies, hubs, second-brain knowledge bases) exist within the organization; several are still private and are not listed here. No private repository is implied to be open.
> **RU:** Внутри организации существуют и другие репозитории ASRP (исследования, хабы, базы знаний «второго мозга»); некоторые из них пока приватны и здесь не перечислены. Ни один приватный репозиторий не выдаётся за открытый.

<div align="center">

### Patent Portfolio / Патентный портфель

</div>

> **EN / RU:** This press archive is **not** the subject of any patent filing — it is a record of media coverage, not intellectual property. The table below lists the ASRP organization's grounding patents for cross-reference only.
> Этот пресс-архив **не** является объектом патентной заявки — это запись медийного освещения, а не интеллектуальная собственность. Таблица ниже приводит патенты-основания организации ASRP только для перекрёстной ссылки.

| Patent / Патент | Application / Заявка | Link / Ссылка |
|----------------|---------------------|---------------|
| **Fractal Biomedical System / Фрактальная биомедицинская система** | KZ 2025/1095.1 | [View / Просмотр](https://github.com/denisbanchenko/Kazpatent_Fractal_Biomedical_System_Patent) |
| **ASRP.art / ПНИР.искусство** | KZ 2025/0592.1 + PCT | [View / Просмотр](https://github.com/denisbanchenko/Kazpatent_Axionetic_Sensing_Reactions_Platform_in_Art_Patent) |
| **ASRP.drift / ПНИР.дрифт** | KZ 413554 | [View / Просмотр](https://github.com/denisbanchenko/Kazpatent_Advanced_Synchro_Resonance_Platform_For_Deep_Resonant_Patent) |
| **GFS / ГСП** | KZ 2025/1096.1 | [View / Просмотр](https://github.com/denisbanchenko/Kazpatent_Global_Forecasting_System_Patent) |
| **Biophotonic Neurodiagnostic / Биофотонная нейродиагностика** | KZ 2025/1097.1 | [View / Просмотр](https://github.com/denisbanchenko/Kazpatent_Biophotonic_Neurodiagnostic_System_Patent) |
| **Inspira-X / Инспира-X** | KZ 2025/0914.1 | [View / Просмотр](https://github.com/denisbanchenko/Kazpatent_Inspira-X_Respiratory_Analysis_Patent) |
| **Body Food System / Система питания организма** | _pending / ожидается_ | [View / Просмотр](https://github.com/denisbanchenko/Kazpatent_Body_Food_System_Patent) |

> **Patent status note / Примечание о статусе патентов:** applications are provisional/pending unless granted; patent status is not asserted as confirmed. / Заявки являются предварительными/на рассмотрении, пока не выдан патент; статус патента не утверждается как подтверждённый.

---

## CONTACT / КОНТАКТЫ

<div align="center">

### Corporate Contact / Корпоративные контакты

</div>

| Field / Поле | Value / Значение |
|--------------|------------------|
| **Organization / Организация** | ТОО "Перспективные Научно-Исследовательские Разработки" / Advanced Scientific Research Projects LLP |
| **Country / Страна** | Republic of Kazakhstan / Республика Казахстан |
| **Website / Веб-сайт** | [asrp.tech](https://asrp.tech) |
| **Email / Эл. почта** | info@asrp.tech |

| Purpose / Цель | Contact / Контакт |
|---------------|------------------|
| **General Inquiries / Общие вопросы** | info@asrp.tech |
| **Research Collaboration / Научное сотрудничество** | info@asrp.tech |
| **Security Issues / Безопасность** | info@asrp.tech |

> ⚠️ **Address / Адрес:** use the organization's registered address only — not any member's home address. / Используйте только зарегистрированный адрес организации — не домашний адрес кого-либо из участников.

---

**Last Updated / Последнее обновление:** December 2026 / Декабрь 2026
**Status / Статус:** The archive holds 61 entries (2021–2026): 24 confirmed live, 5 not found by web search, 5 with archived text whose original and web-archive links were checked but whose text was not compared with the live page, and 27 link-only entries added 2026-12-14 (18 of them ASRP's own publications); no invented outlets or dates. / В архиве 61 запись (2021–2026): 24 подтверждены как живые, 5 не найдены веб-поиском, 5 с текстом в архиве (ссылки на оригинал и веб-архив проверены, текст с живой страницей не сверен), и 27 записей «только ссылка», добавленных 2026-12-14 (из них 18 — собственные публикации ASRP); названия изданий и даты не выдуманы.

---

## NAVIGATION INDEX / НАВИГАЦИОННЫЙ ИНДЕКС

[Overview / Обзор](#overview--обзор) · [Press Mentions Registry / Реестр упоминаний](#press-mentions-registry--реестр-упоминаний-прессы) · [Status Breakdown / Разбивка по статусам](#status-breakdown--разбивка-по-статусам) · [Structure / Структура](#structure--структура) · [Security / Безопасность](#security--безопасность) · [ASRP Ecosystem / Экосистема ASRP](#asrp-ecosystem--экосистема-asrp) · [Contact / Контакты](#contact--контакты)
