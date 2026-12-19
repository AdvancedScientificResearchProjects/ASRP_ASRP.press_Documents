[← ASRP_ASRP.press_Documents](README.ru.md) · [English](CONTRIBUTING.md) | Русский

# Как участвовать

## Добавить материал прессы
1. Создайте папку `press-mentions/<slug>/` (строчные буквы, дефисы; slug — постоянный идентификатор).
2. Добавьте `meta.yaml` как минимум с полями `id` (= slug), `type: media_mention`, `title`, `title_ru`, `date`,
   `outlet`, `language`, `original_source_url` (или `null`), `status` (`live`, `not-found` или `unverified`) и
   `status_note` — как установлен статус. Издание и дату берите из материала как напечатано; не угадывайте.
3. Добавьте `README.md` (название, дата и издание, ссылка, статус, одна строка о содержании, ссылка на `meta.yaml`) и,
   если ASRP может хранить текст, `article.ru.md` с оригиналом. Машинные переводы — в `article.en/es/de.md`, с пометкой.
4. Пересоберите и проверьте:
   ```
   python3 tools/showcase/build_pages.py
   python3 tools/build_knowledge_views.py
   npm ci && node scripts/build-index.mjs
   python3 -m unittest discover -s tests/showcase
   python3 -I tools/showcase/verify_no_loss.py
   ```
5. Запись в уголке знаний для нового материала делается по стандарту знаний ASRP (пишет и проверяет разные агенты);
   до этого материал показан без записи, и проверка может предупреждать (K18).

## Изменить статус
Поправьте `meta.yaml` материала (`status`, `status_note`, `original_source_url`) и пересоберите. Каталог
(`guide/CATALOG.ru.md`), числа и рисунки следуют из него; реестр `press-mentions/README.md` и `press-mentions/meta.yaml`
ведётся вручную.

`tools/showcase/verify_no_loss.py` проверяет слой витрины относительно базового коммита (`BASE_SHA` в
`tools/showcase/showcase_facts.py`; нужна полная история git). Новые или изменённые файлы в папках содержимого
`press-mentions/` и `knowledge/` её не ломают; удалённый или переименованный файл содержимого либо изменённый файл вне
этих папок — ломают. После добавления материала пересоберите страницы, чтобы вычисленные числа совпали (проверка H8).

## Правила
Сообщения коммитов — по Conventional Commits. Не правьте сгенерированные файлы руками (список — в [AGENTS.md](AGENTS.md)).
Страницы — английский и русский двойники с одинаковым содержанием.
