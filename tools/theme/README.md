# Theme / Тема

`asrp-dark.json` is the ASRP colour theme, vendored byte for byte from the
[ASRP_Research_Hub](https://github.com/AdvancedScientificResearchProjects/ASRP_Research_Hub) theme (`tools/theme/`).
Do not edit it here; update it there first, then copy it again.
`tools/showcase/figures.py` reads it for every figure of this archive.

`asrp-dark.json` — цветовая тема ASRP, перенесённая байт в байт из темы репозитория
[ASRP_Research_Hub](https://github.com/AdvancedScientificResearchProjects/ASRP_Research_Hub) (`tools/theme/`).
Не правьте её здесь: сначала обновите её там, затем скопируйте заново.
Её читает `tools/showcase/figures.py` для каждого рисунка этого архива.

`press.json` names the roles of this archive's figures (masthead rule, kicker, fold line, title, as-of date) and the
hub token each one uses (violet `accent2`, `text`, gold `implemented`). It adds no colour and no font: the press draws in
the hub palette. `tools/showcase/figures.py` refuses a colour or font in it, and `tests/showcase/test_showcase.py`
checks that.

`press.json` называет роли рисунков архива (линейка шапки, подпись, линия сгиба, заголовок, дата) и ключ темы хаба для
каждой (фиолетовый `accent2`, `text`, золотой `implemented`). Он не добавляет ни цвета, ни шрифта: архив рисует в палитре
хаба. `tools/showcase/figures.py` не примет в нём цвет или шрифт, а `tests/showcase/test_showcase.py` это проверяет.
