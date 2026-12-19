# Архив прессы ASRP

<a id="asrp-press-archive"></a><a id="архив-прессы-asrp"></a>

[English](README.md) · Русский

> **Паспорт:** `ASRP_ASRP.press_Documents` · статус `active` · классификация `PUBLIC` · машиночитаемо: [`metadata.yaml`](./metadata.yaml)

**Архив прессы об ASRP (Advanced Scientific Research Projects) и публикаций авторов ASRP, хранимых для архива.**

> **Материал третьего лица, приводится для архива.** Материалы других изданий хранятся так, как их написало издание: если материал неверно излагает факт об ASRP, его текст не исправляется. Права на каждый сторонний материал остаются у издания и автора.

<div align="center">

[![ASRP](https://img.shields.io/badge/ASRP-Research-blue)](https://github.com/AdvancedScientificResearchProjects)
![Language](https://img.shields.io/badge/Language-EN%2F%2FRU-brightgreen)
![Mode](https://img.shields.io/badge/Mode-Hub-informational)
![Status](https://img.shields.io/badge/Status-Active-success)

</div>

---

**Навигация:** [Что это](#что-это) · [Найти материал](#найти-материал) · [Состояние](#состояние) · [Проверить утверждение](#проверить-утверждение) · [Структура](#структура) · [Безопасность](#безопасность) · [Экосистема ASRP](#экосистема-asrp) · [Лицензия](#лицензия) · [Контакты](#контакты) · [Как собрана эта страница](#как-собрана-эта-страница) · [Навигационный индекс](#навигационный-индекс)

**Путеводитель:** [Каталог всех записей (61)](guide/CATALOG.ru.md) · [Рисунки](guide/FIGURES.ru.md) · [Виды уголка знаний](guide/knowledge/README.ru.md) · [Прежний README (архив)](archive/README_pre-showcase_7bfc845.md)

## Что это

<a id="overview--обзор"></a><a id="english"></a><a id="русский"></a>

На 2026-12-14 (последняя проверка ссылок, записанная в записях) в архиве **61** записей с датами с 2021-08-10 по 2026-09-10 (у 2 указан только год, у 1 даты нет): материалы прессы, где названы ASRP, её люди или её исследования (осознанные сновидения, сомнология, нейротехнологии), из изданий (29); для 5 материалов оригинальное издание не найдено. Записей, которые являются собственными колонками, интервью и постами ASRP (`attribution: asrp-publication`): 25. Здесь чужие слова, а не результаты ASRP. Каждое число на этой странице вычислено по файлам скриптом `tools/showcase/build_pages.py`.

**Зачем этот архив.** Ссылки в прессе гниют: издания перестраиваются, статьи снимают, сайты исчезают. Каждая запись хранит метаданные материала, ссылку на оригинал и, если он есть в архиве, текст — независимо от того, открывается ли оригинал. Русские тексты первых записей взяты из базы данных собственного сайта ASRP asrp.media (2026-07-09); ссылки на оригиналы проверены веб-поиском 2026-07-10 и последующими проходами, их даты — в `meta.yaml` каждой записи. Тексты на английском, испанском и немецком — машинные переводы. Архив — это обычные Markdown и YAML, для людей и для ИИ-агентов. Это не экспериментальное исследование: протоколов и результатов здесь нет.

<picture><source media="(max-width: 600px)" srcset="guide/figures/phone/clippings-wall-mobile.ru.svg"><img src="guide/figures/clippings-wall.ru.svg" alt="Каждый материал на своей дате и в своём издании"></picture>

<details><summary>Описание рисунка</summary>

На 2026-12-14: записей 61, с 2021-08-10 по 2026-09-10. Одна отметка — один материал, одна строка — одно издание. Отметка стоит на дате материала, её форма — состояние ссылки. Материалов по изданиям: habr.com 7, samara.aif.ru 7, tproger.ru 7, mospravda.ru 3, 1prime.ru 2, asrp.media 2, astanahub.com 2, digital-report.ru 2, medzdrav.info 2, panor.ru 2, youtube.com 2, argumenti.ru 1, braintools.ru 1, decornews.ru 1, dzen.ru 1, en.wikipedia.org 1, forbes.ru 1, get-investor.ru 1, hoff.ru 1, iz.ru 1, kp.ru 1, linkedin.com 1, oatext.com 1, osnmedia.ru 1, postnews.ru 1, qje.su 1, ria.ru 1, rzd-partner.ru 1, severpost.ru 1, издание не подтверждено 5. Материалов по годам: 2021 7, 2022 7, 2023 15, 2024 12, 2025 15, 2026 4, без даты 1. Ссылка на оригинал: жива: открылась при проверке (51); оригинал не найден (5); ещё не проверена (5).

</details>

## Найти материал

<a id="press-mentions-registry--реестр-упоминаний-прессы"></a>

- [guide/CATALOG.ru.md](guide/CATALOG.ru.md): все записи (61) по датам, с изданием, состоянием ссылки и тем, что хранит архив; собрано из `meta.yaml` каждой записи.
- [`press-mentions/README.md`](press-mentions/README.md): реестр, который ведётся вручную; в его машиночитаемом двойнике [`press-mentions/meta.yaml`](press-mentions/meta.yaml) записей: 61. Проверенное состояние каждого материала — в его собственном `meta.yaml`.
- [`press-mentions/`](press-mentions/): по папке на запись. [`press-mentions/index.json`](press-mentions/index.json): машинный индекс, его пишет `scripts/build-index.mjs`; [`metadata.yaml`](metadata.yaml): паспорт репозитория.
- [`data/press.jsonld`](data/press.jsonld): JSON-LD schema.org (Dataset и ItemList всех записей, 61), его пишет `tools/build_jsonld.py`.

## Состояние

<a id="status-breakdown--разбивка-по-статусам"></a>

| Что · откуда вычислено | Значение |
|---|---:|
| Материалы (папки в `press-mentions/` с `meta.yaml`)<br><sub>`press-mentions/*/meta.yaml`</sub> | 61 |
| Ссылка на оригинал: страница открылась при проверке / не найдена / ещё не проверена<br><sub>поле `status:` в `meta.yaml` каждого материала</sub> | 51 / 5 / 5 |
| Из открывшихся страниц тот же материал: подтверждено / вероятно / не проверено<br><sub>`source_confidence:` у материалов `live`</sub> | 41 / 2 / 8 |
| Даты, отличающиеся от живой страницы<br><sub>дата публикации в `status_note:` и `date:`: `al-borsa-what-is-types-of-trading-platforms-and-how-to-make-money-from-them`, `al-mustathmir-ma-hi-tabi-at-al-nashat-wa-kayfiat-istithmar-ra-s-al-mal-li-tahqiq-al-rubh`, `study-of-clear-dreams-in-russia`</sub> | 3 |
| Русский текст сохранён (`article.ru.md`)<br><sub>файлы в папке материала</sub> | 28 |
| Только метаданные и ссылка<br><sub>материалы без `article.ru.md`</sub> | 33 |
| Машинные переводы EN, ES, DE (`article.en/es/de.md`)<br><sub>файлы в папке материала</sub> | 23 |
| Материалы с изображениями<br><sub>папки `images/image-*`</sub> | 8 (24 — всего изображений) |
| Даты<br><sub>`date:`; только год: 2, без даты: 1</sub> | 2021-08-10 – 2026-09-10 |
| Материалы, опубликованные самой ASRP<br><sub>`attribution: asrp-publication`</sub> | 25 |
| Перечислены в реестре `press-mentions/meta.yaml`<br><sub>`entities` реестра</sub> | 61 |

Все материалы внесены в реестр.

<picture><source media="(max-width: 600px)" srcset="guide/figures/phone/what-is-kept-mobile.ru.svg"><img src="guide/figures/what-is-kept.ru.svg" alt="Что архив хранит о каждом материале"></picture>

<details><summary>Описание рисунка</summary>

На 2026-12-14: каждая полоса — все записи (61). Числа — материалы, если не сказано иное. Ссылка на оригинал: 51 жива, 5 не найдена, 5 ещё не проверена. Текст в архиве: 28 русский текст сохранён, 33 только метаданные и ссылка. Машинные переводы на EN, ES, DE: 23 переведено, 5 только русский, 33 нет текста. Изображения со страницы оригинала: 8 с изображениями, 53 без изображений, всего изображений: 24. Запись в уголке знаний: 55 есть запись, 6 нет текста для разбора.

</details>

## Проверить утверждение

Уголок знаний (`knowledge/`) читает материалы как целое: что утверждает каждый, на что опирается утверждение и какие утверждения о корпусе в целом держатся. Вывод записывает, что говорит материал; это не результат ASRP и не проверенный факт.

| Что · откуда вычислено | Значение |
|---|---:|
| Материалы с записью документа<br><sub>`knowledge/documents/*.yaml`</sub> | 55 |
| Выводы: что говорит материал, по одному утверждению<br><sub>`knowledge/findings/*.yaml`</sub> | 875 |
| Статус записи proven / stated / open<br><sub>`record_status`; `proven` значит, что второй агент подтвердил: материал это говорит, а не что это верно</sub> | 411 / 287 / 177 |
| Уровень доказательства E0 / E1 / E2–E4<br><sub>`evidence_level`</sub> | 684 / 191 / 0 |
| Источники, на которые ссылаются материалы<br><sub>`knowledge/sources.yaml`</sub> | 188 (84 найдено, 31 вероятно, 73 не найдено) |
| Утверждения хаба о корпусе в целом<br><sub>`knowledge/claims.yaml`, `verification.semantic`</sub> | 48 (29 держатся в этой формулировке, 19 открыты) |

<picture><source media="(max-width: 600px)" srcset="guide/figures/phone/what-it-rests-on-mobile.ru.svg"><img src="guide/figures/what-it-rests-on.ru.svg" alt="На чём стоят утверждения прессы"></picture>

<details><summary>Описание рисунка</summary>

Выводов: 875, записаны по материалам (55) в уголке знаний (knowledge/findings/). На что опирается каждый вывод: только собственные слова материала 549; безымянные источники: «учёные говорят» 116; названный человек, организация или работа без ссылки 116; напечатанная ссылка: название, адрес или DOI 85; смесь перечисленного 9. Сила доказательства тех же выводов: E0 только заявлено: 684, E1 есть документ, данных нет: 191, E2, E3, E4: 0. Утверждения хаба: о корпусе в целом (knowledge/claims.yaml): 29 держатся в этой формулировке, 19 открыты: проверка нашла только более узкую.

</details>

Виды по материалам и утверждениям: [guide/knowledge/README.ru.md](guide/knowledge/README.ru.md) (собирает `tools/build_knowledge_views.py`). Записи: [`knowledge/README.md`](knowledge/README.md), [`knowledge/hub.md`](knowledge/hub.md), [`knowledge/claims.yaml`](knowledge/claims.yaml).

## Структура

<a id="structure--структура"></a>

```
ASRP_ASRP.press_Documents/
├── README.md, README.ru.md      # эта страница и её английский двойник (генерируются)
├── metadata.yaml                # паспорт репозитория (генерируется)
├── data/press.jsonld            # JSON-LD schema.org (генерируется)
├── press-mentions/
│   ├── README.md, meta.yaml     # реестр, ведётся вручную
│   ├── index.json               # машинный индекс (scripts/build-index.mjs)
│   └── <slug>/                  # по папке на запись: 61
│       ├── README.md, meta.yaml # краткое описание и структурированные метаданные
│       ├── article.ru.md        # русский текст: записей 28
│       ├── article.en|es|de.md  # машинные переводы: записей 23
│       └── images/image-NN/     # фото + meta.yaml (описание написано ИИ): изображений 24, записей 8
├── knowledge/                   # уголок знаний: что утверждают материалы и на что это опирается
├── guide/                       # каталог, рисунки, виды уголка знаний (генерируются)
├── tools/, tests/               # генераторы и проверки
└── archive/                     # прежние README и паспорт (ссылки на закрытые репозитории убраны)
```

Изображения скачаны со страниц статей-источников; у каждого есть `meta.yaml` с описанием, написанным ИИ.

## Безопасность

<a id="security--безопасность"></a><a id="data-classification--классификация-данных"></a>

### Классификация данных

| Уровень | Доступ | Маркировка | Описание |
|----------------|-----------------|---------------------|----------------------|
| **ПУБЛИЧНЫЙ** | Открытый | ЗЕЛЁНЫЙ | Общая информация |
| **ИССЛЕДОВАТЕЛЬСКИЙ** | Только команда | ЖЁЛТЫЙ | Исследовательские данные |
| **ОГРАНИЧЕННЫЙ** | Основная команда | КРАСНЫЙ | Конфиденциальный анализ |
| **ВНУТРЕННИЙ** | Только директор | ЧЁРНЫЙ | Только обзор уровня директора |

> **Примечание:** всё содержимое этого архива относится к уровню **ПУБЛИЧНЫЙ**: он воспроизводит уже опубликованную прессу и материалы, которые опубликовала сама ASRP. Частная контактная информация журналистов или источников не хранится сверх публичных подписей авторов.

Запросы на удаление и сообщения: [SECURITY.ru.md](SECURITY.ru.md).

## Экосистема ASRP

<a id="asrp-ecosystem--экосистема-asrp"></a><a id="related-repositories--связанные-репозитории"></a>

### Связанные репозитории

- [ASRP_ASRP.press_Documents](https://github.com/AdvancedScientificResearchProjects/ASRP_ASRP.press_Documents): Архив прессы (этот репозиторий)
- [ASRP_UAP_Reverse_Engineering_Study](https://github.com/AdvancedScientificResearchProjects/ASRP_UAP_Reverse_Engineering_Study): Хаб исследований НАЯ
- [ASRP_Hyperbolic_Field_Agricultural_Study](https://github.com/AdvancedScientificResearchProjects/ASRP_Hyperbolic_Field_Agricultural_Study): Исследование влияния гиперболических полей на растения и семена

Связанный репозиторий: [ASRP Research Hub](https://github.com/AdvancedScientificResearchProjects/ASRP_Research_Hub), реестр исследований ASRP. Его JSON-LD и [`data/press.jsonld`](data/press.jsonld) называют ASRP одним и тем же ROR-идентификатором, поэтому графы связываются.

Внутри организации есть и другие репозитории ASRP (исследования, хабы, базы знаний); приватные здесь не перечислены. Ни один приватный репозиторий не выдаётся за открытый.

### Патентные заявки

<a id="patent-portfolio--патентный-портфель"></a>

Этот архив прессы не является предметом патентной заявки: это запись освещения в СМИ. В таблице — патентные заявки, связанные с исследованиями ASRP, только для перекрёстной ссылки. Заявители — физические лица (изобретатели); передача прав компании ASRP документами не оформлена.

| Предмет | Заявка · репозиторий заявителя |
|---|---|
| **Fractal Biomedical System** | KZ 2025/1095.1<br>[Просмотр](https://github.com/denisbanchenko/Kazpatent_Fractal_Biomedical_System_Patent) |
| **ASRP.art** | KZ 2025/0592.1<br>[Просмотр](https://github.com/denisbanchenko/Kazpatent_Axionetic_Sensing_Reactions_Platform_in_Art_Patent) |
| **ASRP.drift** | KZ 2026/0347.1 (413554 — её входящий номер)<br>[Просмотр](https://github.com/denisbanchenko/Kazpatent_Advanced_Synchro_Resonance_Platform_For_Deep_Resonant_Patent) |
| **GFS** | KZ 2025/1096.1<br>[Просмотр](https://github.com/denisbanchenko/Kazpatent_Global_Forecasting_System_Patent) |
| **Biophotonic Neurodiagnostic** | KZ 2025/1097.1<br>[Просмотр](https://github.com/denisbanchenko/Kazpatent_Biophotonic_Neurodiagnostic_System_Patent) |
| **Inspira-X** | KZ 2025/0914.1<br>[Просмотр](https://github.com/denisbanchenko/Kazpatent_Inspira-X_Respiratory_Analysis_Patent) |
| **Body Food System** | заявка на патент документами не подтверждена; регистрация US Copyright TXu002116250 — запись об авторском праве, не патент |

Состояние (снимок кабинета Казпатента на 2026-07-14): заявки на стадиях экспертизы; выдача патента ни по одной не подтверждена. Международная заявка PCT/KZ2026/000010 (ASRP.art) считается изъятой с 2026-05-12. Срок ответа по заявке ASRP.drift истёк 2026-08-18; её текущее состояние не подтверждено.

## Лицензия

Собственные тексты ASRP, метаданные, индексы и README распространяются по лицензии [CC BY 4.0](LICENSE); код (`scripts/`, `tools/`, `tests/`) — по лицензии [MIT](LICENSE-code). Материалы третьих лиц ASRP не лицензирует: права остаются у авторов и изданий. В [NOTICE.md](NOTICE.md) перечислены записи третьих лиц (36) и публикации ASRP (25). Страница каждой записи и каждый файл статьи начинаются с метки «Материал третьего лица, приводится для архива» или «Публикация ASRP», с изданием, автором (если записан), датой, ссылкой на оригинал и архивной копией (если записана); каждый машинный перевод помечен. Авторские права (c) 2021-2026 принадлежат Advanced Scientific Research Projects LLC. Правообладателям: пишите на info@asrp.tech (см. NOTICE.md).

## Контакты

<a id="contact--контакты"></a><a id="corporate-contact--корпоративные-контакты"></a>

### Корпоративные контакты

| Поле | Значение |
|---|---|
| **Организация** | Advanced Scientific Research Projects LLC (штат Флорида, США) |
| **Адрес для патентной корреспонденции** | ТОО «Перспективные научно-исследовательские разработки» (Республика Казахстан) |
| **Веб-сайт** | [asrp.tech](https://asrp.tech) |
| **Эл. почта** | info@asrp.tech |

| Цель | Контакт |
|---------------|------------------|
| **Общие вопросы** | info@asrp.tech |
| **Научное сотрудничество** | info@asrp.tech |
| **Безопасность** | info@asrp.tech |

> ⚠️ **Адрес:** Используйте только зарегистрированный адрес организации — не домашний адрес кого-либо из участников.

**Последнее обновление:** 2026-12-14

## Как собрана эта страница

Эту страницу, её английский двойник, `metadata.yaml`, `guide/` и рисунки собирает `tools/showcase/build_pages.py` из файлов репозитория; вручную их не правят. `python3 -I tools/showcase/verify_no_loss.py` проверяет этот слой относительно базового коммита `7bfc845` (main до слоя): все прочие файлы вне папок содержимого `press-mentions/` и `knowledge/` совпадают побайтно; прежние README и паспорт лежат в [`archive/`](archive/) без изменений, кроме ссылок на закрытые репозитории: они заменены простым текстом (список в `tools/showcase/redactions.json`); каждая ссылка, каждый якорь и каждая английская или русская половина каждой старой строки есть на этой странице или на её английском двойнике, либо снята с проверки с причиной в `tools/showcase/waivers.json`. Новые записи в папках содержимого проверку не ломают. Сборка: `python3 tools/showcase/build_pages.py` и `python3 tools/build_knowledge_views.py`. Тесты: `python3 -m unittest discover -s tests/showcase`. На телефоне каждый рисунок показывает свой портретный двойник и свёрнутое текстовое описание (`tools/showcase/mobile_pictures.py`); что проверить вручную: [guide/qa/PHONE_CHECK.ru.md](guide/qa/PHONE_CHECK.ru.md).

## Навигационный индекс

<a id="quick-navigation--быстрая-навигация"></a><a id="navigation-index--навигационный-индекс"></a>

[Что это](#overview--обзор) · [Найти материал](#press-mentions-registry--реестр-упоминаний-прессы) · [Состояние](#status-breakdown--разбивка-по-статусам) · [Структура](#structure--структура) · [Безопасность](#security--безопасность) · [Экосистема ASRP](#asrp-ecosystem--экосистема-asrp) · [Контакты](#contact--контакты)
