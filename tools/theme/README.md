# Theme / Тема

`asrp-dark.json` is the ASRP colour theme, vendored byte for byte from the
[ASRP_Research_Hub](https://github.com/AdvancedScientificResearchProjects/ASRP_Research_Hub) theme (`tools/theme/`).
Do not edit it here; update it there first, then copy it again.
`tools/showcase/figures.py` reads it for every figure of this archive.

`asrp-dark.json` — цветовая тема ASRP, перенесённая байт в байт из темы репозитория
[ASRP_Research_Hub](https://github.com/AdvancedScientificResearchProjects/ASRP_Research_Hub) (`tools/theme/`).
Не правьте её здесь: сначала обновите её там, затем скопируйте заново.
Её читает `tools/showcase/figures.py` для каждого рисунка этого архива.

`press.json` is this archive's own layer over the hub theme: two colours (newsprint `paper`, `sepia`) and a serif for
titles. It may only add tokens; `tools/showcase/figures.py` refuses a key that redefines a hub token, and
`tests/showcase/test_showcase.py` checks that and the contrast of each added colour on every card surface.

`press.json` — собственный слой архива поверх темы хаба: два цвета (газетный `paper`, `sepia`) и шрифт с засечками
для заголовков. Он может только добавлять ключи; `tools/showcase/figures.py` не примет ключ, переопределяющий ключ
хаба, а `tests/showcase/test_showcase.py` проверяет это и контраст каждого добавленного цвета на всех фонах карточек.
