# Changelog

All notable changes to Cairn. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and versions follow [Semantic Versioning](https://semver.org/). New entries are written by
release-please from Conventional Commits on `main`; see [docs/WORKFLOW.md](docs/WORKFLOW.md).

## [0.24.0](https://github.com/al-jpacho/cairn/compare/v0.23.2...v0.24.0) (2026-12-21)


### Added

* **plan:** give the Harada charts a view of their own, with every active chart ([7fde697](https://github.com/al-jpacho/cairn/commit/7fde69782497b29dfe8c0d9cbf46ff920ebf85bf))
* **today:** add Next 3 and Also today under the Top 3 ([aef2e66](https://github.com/al-jpacho/cairn/commit/aef2e66b031590066d1c589bfb9c4d7a3481896f))


### Docs

* describe Next 3, Also today and the open-items cap ([55517c0](https://github.com/al-jpacho/cairn/commit/55517c06090983711c201887475670a94770f51a))
* describe Plan's overview and Today reading every active chart ([936db79](https://github.com/al-jpacho/cairn/commit/936db79c130610194f37f60ed19e2c4b44697a7d))
* **screenshots:** retake for the Plan tab and add Plan's overview ([2c94b32](https://github.com/al-jpacho/cairn/commit/2c94b328c532bd4ef996b4ce8598cbcd467be3b5))
* **screenshots:** show Next 3 and Also today on Today ([4933648](https://github.com/al-jpacho/cairn/commit/493364817057f12db297f3e3e2503a4374b51c4c))

## [0.23.2](https://github.com/al-jpacho/cairn/compare/v0.23.1...v0.23.2) (2026-12-21)


### Fixed

* **screenshots:** open Today with ⌘D on a Mac, since Ctrl-D is now left to the text box ([2cdc498](https://github.com/al-jpacho/cairn/commit/2cdc498ae31e535626dcfd499edf00ec159f45cd))

## [0.23.1](https://github.com/al-jpacho/cairn/compare/v0.23.0...v0.23.1) (2026-12-20)


### Fixed

* **today:** ignore a held Escape's repeats, and Escape over the File now screen ([16e9d27](https://github.com/al-jpacho/cairn/commit/16e9d27e0dfbcfb2405e06d5b9e1f9730c44f1cb))
* **today:** keep All next actions through mini mode, and leave Ctrl-D alone on a Mac ([dd618ab](https://github.com/al-jpacho/cairn/commit/dd618abcb6b7066e70c794e7870429d0b0d2e6bb))
* **today:** let Escape leave Today wherever focus is, and drop the filter with every task ([e0dbc18](https://github.com/al-jpacho/cairn/commit/e0dbc185a4a8f97f07b26f05fee6ab2a328a79cc))
* **today:** show what's due again on ⌥3 and after leaving Today ([8af6b4c](https://github.com/al-jpacho/cairn/commit/8af6b4c1bcfe71536b1a7d30c74652c5033f7bde))


### Changed

* **today:** let openToday("all") draw every next action itself ([f484b2c](https://github.com/al-jpacho/cairn/commit/f484b2cde2f6df355783e9f8af556e97626be5b2))


### Docs

* list the clipboard image shortcut in the smoke test again ([835cabb](https://github.com/al-jpacho/cairn/commit/835cabbfee841f2bc1918e44c96d8909d45621e3))
* list Today's newer smoke checks in SYNCING ([42b8738](https://github.com/al-jpacho/cairn/commit/42b8738f96175e1fbeb098b49dcc172f8caa5be9))
* note that ⌥3 and leaving Today go back to what's due ([a659486](https://github.com/al-jpacho/cairn/commit/a65948654fbb2a2cb17608c1b79322c371192cc2))
* **syncing:** list the Today Escape checks in the smoke summary ([7485234](https://github.com/al-jpacho/cairn/commit/74852347b318680df803fe3504daa5d986ffd065))

## [0.23.0](https://github.com/al-jpacho/cairn/compare/v0.22.0...v0.23.0) (2026-12-20)


### Added

* **capture:** capture a clipboard image from anywhere, and give photos in inbox/ their words ([b5f8e0a](https://github.com/al-jpacho/cairn/commit/b5f8e0a34377b01336ad7a0a101314e40966cc50))
* **today:** add a Today tab for the check-in, what's due, the weekly review and the chart ([25847aa](https://github.com/al-jpacho/cairn/commit/25847aa26cc1a1860c63a454bd3a05f46640062c))


### Docs

* describe image capture from anywhere and photos in inbox/ ([5dd9246](https://github.com/al-jpacho/cairn/commit/5dd9246b6ad44f033b010ed7ea678967dc066022))
* describe the Today tab and the triage hub, retake screenshots ([e4b85f9](https://github.com/al-jpacho/cairn/commit/e4b85f9467cec29b5d31a9021a7ac124578e46ed))

## [0.22.0](https://github.com/al-jpacho/cairn/compare/v0.21.2...v0.22.0) (2026-12-20)


### Added

* **hub:** open the inbox hub at a tab with ⌥1–8 from other views ([17eb6d6](https://github.com/al-jpacho/cairn/commit/17eb6d62afe04b90ded3a083b4b330caa45b4d31))
* **search:** go to any view or hub tab from ⌘K ([6953ea5](https://github.com/al-jpacho/cairn/commit/6953ea5a031fb0ad438f5717ff4640aa0af8f487))


### Docs

* describe ⌥1–8 for hub tabs and Go to in ⌘K, add a ⌘K screenshot ([4be0b95](https://github.com/al-jpacho/cairn/commit/4be0b95d6aa4017645c54c52d1586aa981953e73))

## [0.21.2](https://github.com/al-jpacho/cairn/compare/v0.21.1...v0.21.2) (2026-12-20)


### Fixed

* **a11y:** fix the serious axe-core violations the smoke check finds, in both themes ([0a7c4b9](https://github.com/al-jpacho/cairn/commit/0a7c4b9fab93858513aab41caf87d81de81a70fe))


### Docs

* describe the accessibility rules and the axe-core step ([6e8d3a6](https://github.com/al-jpacho/cairn/commit/6e8d3a657a2b7c0b5ae24ba385d9822ff05386e6))
* retake screenshots for the accessibility fixes ([45732e0](https://github.com/al-jpacho/cairn/commit/45732e067bad7d7d72a1a5166a4c48cf852e649d))

## [0.21.1](https://github.com/al-jpacho/cairn/compare/v0.21.0...v0.21.1) (2026-12-20)


### Fixed

* **security:** confine writes to the vault, quote shell words and treat captured text as data ([b260544](https://github.com/al-jpacho/cairn/commit/b260544f63ee8ce7f4c0ebcb9f7b7e5abbff78e6))


### Docs

* add SECURITY.md with the audit, the fixes and the risk that's left ([1fa5a70](https://github.com/al-jpacho/cairn/commit/1fa5a7002020a5e3e85cca8699a5b8c1799d4289))

## [0.21.0](https://github.com/al-jpacho/cairn/compare/v0.20.0...v0.21.0) (2026-12-20)


### Added

* **settings:** move your name and personal prompt rules into Settings › Your wording ([20e43ca](https://github.com/al-jpacho/cairn/commit/20e43caf3a9d251e7a0dd5a979b7275b7eda77eb))


### Docs

* describe Your wording and the one-publish release once wording is in Settings ([349a908](https://github.com/al-jpacho/cairn/commit/349a9086f004595878be573566adc1bde81e192d))

## [0.20.0](https://github.com/al-jpacho/cairn/compare/v0.19.0...v0.20.0) (2026-12-20)


### Added

* **map:** add tasks from the Board ([72f6fb1](https://github.com/al-jpacho/cairn/commit/72f6fb10bd6f0ee3281beadc8503b66405807709))
* **map:** edit a task's words and due date in place, and Edit here ([3eff63a](https://github.com/al-jpacho/cairn/commit/3eff63a1d4b422b094c00ccad59d6d6a5c8c4762))
* **map:** move tasks on the Board like a kanban board ([906d619](https://github.com/al-jpacho/cairn/commit/906d619fd309940deb8d38fb2d7d5c9ea319fbec))
* redraw the map, Next actions and Plan when an edit lands outside Cairn ([fe9bf9e](https://github.com/al-jpacho/cairn/commit/fe9bf9e53c3f8499a34ee369d93d77be982eaa7e))


### Fixed

* check a note for outside changes before Save writes over it ([8eb5448](https://github.com/al-jpacho/cairn/commit/8eb544875a6f32807416c308fc80ba78f6732333))


### Docs

* describe editing tasks and notes without losing Obsidian edits ([3962261](https://github.com/al-jpacho/cairn/commit/3962261c573ff56ec8eebbee9879bd37b591023b))
* describe the Board as a kanban board and adding tasks from it ([bf2cdcb](https://github.com/al-jpacho/cairn/commit/bf2cdcb74372da0b246199a79f1ddbed80732f1c))

## [0.19.0](https://github.com/al-jpacho/cairn/compare/v0.18.0...v0.19.0) (2026-12-20)


### Added

* **next:** group dated tasks into Overdue, Today and This week, with an overdue chip ([d344dc8](https://github.com/al-jpacho/cairn/commit/d344dc88cfd428a5e267dc1284de8dce186e79aa))
* **search:** filter by images, type, folder and date modified, typed or with chips ([33ebf35](https://github.com/al-jpacho/cairn/commit/33ebf35b5749ddfd493f62e5c25082d5675f83e5))


### Fixed

* **next:** recount the overdue chip after every write, with a write counter ([1b46a22](https://github.com/al-jpacho/cairn/commit/1b46a229be45fb2a60fb3b5b2980f1672b4d0166))
* **search:** open the current words' result on Enter, and list up to 200 for filters alone ([3692535](https://github.com/al-jpacho/cairn/commit/3692535f4534444bb6aad84975d003d63d2ff246))


### Docs

* describe the due date groups and the overdue chip ([5539855](https://github.com/al-jpacho/cairn/commit/55398554a341e1d842cddfe30b447102b3cf065b))
* describe the search filters ([60ccb26](https://github.com/al-jpacho/cairn/commit/60ccb26838663af8fe6a343d52b525a951e42b1f))
* retake screenshots for the due date groups and the overdue chip ([5aca2f4](https://github.com/al-jpacho/cairn/commit/5aca2f419c1b0d787f7cedad7f8604b650b8bfc1))

## [0.18.0](https://github.com/al-jpacho/cairn/compare/v0.17.1...v0.18.0) (2026-12-20)


### Added

* **todoist:** list an unmatched completion once, and add Show again ([f0991fc](https://github.com/al-jpacho/cairn/commit/f0991fc757db920a85a386a5f543f5c014fd66a9))


### Changed

* **search:** rebuild the vault index incrementally by modified time ([64e73ef](https://github.com/al-jpacho/cairn/commit/64e73efb2874028cb41feba508b28265ac18ea6d))


### Docs

* describe the incremental vault index ([903c050](https://github.com/al-jpacho/cairn/commit/903c050db659c09f2c2733355a4256c147514281))
* describe unmatched completions listed once and the quiet list ([45716da](https://github.com/al-jpacho/cairn/commit/45716da1ef36185d09477ba18cc92366cf187608))

## [0.17.1](https://github.com/al-jpacho/cairn/compare/v0.17.0...v0.17.1) (2026-12-20)


### Docs

* point to the File now evals ([efc6b5d](https://github.com/al-jpacho/cairn/commit/efc6b5d25da891f4348be10198991e7092f21012))

## [0.17.0](https://github.com/al-jpacho/cairn/compare/v0.16.0...v0.17.0) (2026-12-20)


### Added

* **week:** add a weekly review that writes daily/YYYY-Www.md ([79e9572](https://github.com/al-jpacho/cairn/commit/79e9572f8bd6f6a91879c12f103d4794435e5a23))


### Docs

* describe the weekly review and its note ([2db609c](https://github.com/al-jpacho/cairn/commit/2db609cdcd681287f19dbee94e551e8ec83b5e7b))

## [0.16.0](https://github.com/al-jpacho/cairn/compare/v0.15.0...v0.16.0) (2026-12-20)


### Added

* **audit:** list notes nothing links to, with one-click links from related notes ([d3c37b4](https://github.com/al-jpacho/cairn/commit/d3c37b43be2b663ff9b3b300727fa8e52deded11))


### Docs

* describe the orphan list, its writes and its log lines ([510c30d](https://github.com/al-jpacho/cairn/commit/510c30da0fe8aed065214aa5dd0fa8f38dbbdb68))

## [0.15.0](https://github.com/al-jpacho/cairn/compare/v0.14.1...v0.15.0) (2026-12-20)


### Added

* **file-now:** run an optional command of yours before and after File now ([ee887ff](https://github.com/al-jpacho/cairn/commit/ee887ff1292f012cdef242adcfc77e34b696088b))


### Docs

* describe the command before and after File now and its risks ([80eac60](https://github.com/al-jpacho/cairn/commit/80eac60ef229a0acd597010ba092a1b11020f246))

## [0.14.1](https://github.com/al-jpacho/cairn/compare/v0.14.0...v0.14.1) (2026-12-20)


### Docs

* describe the app smoke test and ask for a step for each new view ([72bc571](https://github.com/al-jpacho/cairn/commit/72bc5716ffae9c9dd88b9b625713eb73fc5b2557))

## [0.14.0](https://github.com/al-jpacho/cairn/compare/v0.13.0...v0.14.0) (2026-12-19)


### Added

* **graph:** add a Spacing slider to spread notes out or pull them in ([10e3af6](https://github.com/al-jpacho/cairn/commit/10e3af60e89c6f923871672ae6e1f4de8a1857e4))
* **plan:** add a Plan tab that shows one goal as a Harada chart ([f6fffff](https://github.com/al-jpacho/cairn/commit/f6fffff215cec118735cf65d7ac8ccb425cedc33))
* **plan:** add Today, a routine check sheet and daily check-ins written to daily notes ([306a7e9](https://github.com/al-jpacho/cairn/commit/306a7e9569d2a889728d379e911643b86faf2f3a))
* **plan:** sync Harada chart routines with Todoist and close the Today gaps ([21f5acb](https://github.com/al-jpacho/cairn/commit/21f5acb92f8b547b8a8028ecd3d340b34cbcc3f9))


### Docs

* describe Plan's Today and the daily note format ([8b891c5](https://github.com/al-jpacho/cairn/commit/8b891c522eb19ee1884534ef9628c59ceeaec641))
* describe routines in Todoist and the Today gaps, and add two shots ([c00e275](https://github.com/al-jpacho/cairn/commit/c00e275fb071edcb47e2239e72f3423193d56a80))
* describe the graph Spacing slider and retake the graph screenshots ([ca9b50d](https://github.com/al-jpacho/cairn/commit/ca9b50de24a972348afd86be95ef593d143a7041))
* describe the Plan tab and the Harada chart note format ([20470d7](https://github.com/al-jpacho/cairn/commit/20470d7b5346f456e190efac8d0fa259b5e507e7))
* retake the Plan screenshots and add three of Today ([282f094](https://github.com/al-jpacho/cairn/commit/282f0948ffc3c86d6a8e001096e0dd92b505c429))
* retake the screenshots with the Plan tab, and add three shots of it ([1b06193](https://github.com/al-jpacho/cairn/commit/1b06193a8a7b4caba1946842b8a20dd4858a8f6d))

## [0.13.0](https://github.com/al-jpacho/cairn/compare/v0.12.0...v0.13.0) (2026-12-19)


### Added

* **editor:** show images under their line in the capture box ([ca99f53](https://github.com/al-jpacho/cairn/commit/ca99f53d466de97c1acaa6970586db794a45e891))


### Changed

* **editor:** make the capture box CodeMirror behind a textarea-shaped adapter ([a247506](https://github.com/al-jpacho/cairn/commit/a2475064062dd59c6b3f42da6f897de06f98c22f))


### Docs

* describe images in the capture box and add its screenshot ([32595c8](https://github.com/al-jpacho/cairn/commit/32595c852031ca48af29b62d11e46d77b7f2eb1d))
* describe the CodeMirror capture box and how to rebuild it ([dae74ee](https://github.com/al-jpacho/cairn/commit/dae74ee145c10ef6c6309589606fd5c6ee3c7935))

## [0.12.0](https://github.com/al-jpacho/cairn/compare/v0.11.0...v0.12.0) (2026-12-18)


### Added

* **images:** keep image embeds in answers and with their text when filing ([3f0c58f](https://github.com/al-jpacho/cairn/commit/3f0c58f686e5321e5bc11d3578c3d72d445deabf))
* **images:** show image embeds as thumbnails, with a lightbox ([ef68b5c](https://github.com/al-jpacho/cairn/commit/ef68b5cb3f1da1ccf140cd7df2f82858d10f0392))


### Docs

* describe images in Cairn and retake the screenshots ([f43498d](https://github.com/al-jpacho/cairn/commit/f43498d0498e9977d414bb12fcfd15bdef893c8a))

## [0.11.0](https://github.com/al-jpacho/cairn/compare/v0.10.0...v0.11.0) (2026-12-18)


### Added

* **todoist:** bring Todoist completions back into the notes on File now ([d63fbe7](https://github.com/al-jpacho/cairn/commit/d63fbe7feb29db0390c9848aebcd6f8d941e3f55))


### Docs

* describe Todoist read-back and in-Todoist tasks, and retake the screenshots ([633b4b9](https://github.com/al-jpacho/cairn/commit/633b4b97e2732485a93484a87e8adda0402621b3))

## [0.10.0](https://github.com/al-jpacho/cairn/compare/v0.9.0...v0.10.0) (2026-12-17)


### Added

* **map:** drop, add and edit from the Life map, with a key and four more views ([15be651](https://github.com/al-jpacho/cairn/commit/15be6510efc96d062f8232bd04699821e5a81491))


### Docs

* describe dropping, adding and the new Life map views, and retake the screenshots ([5e0900b](https://github.com/al-jpacho/cairn/commit/5e0900b55d4a32ee2bf9f8a9ad83476e232f8c7c))

## [0.9.0](https://github.com/al-jpacho/cairn/compare/v0.8.0...v0.9.0) (2026-12-17)


### Added

* **map:** add a read-only Life map view with Now, Path, Neglected and This week lenses ([574d021](https://github.com/al-jpacho/cairn/commit/574d0211b562737b3d3f7c4b8b264e21bec3f898))


### Fixed

* **header:** put the mode tabs on their own row when the window is too narrow for them ([bd3d8c9](https://github.com/al-jpacho/cairn/commit/bd3d8c9c09b3a88dc1a49abeafa0ae957519122e))


### Docs

* **architecture:** say where capabilities are declared and that run-lint.py runs ([18571c4](https://github.com/al-jpacho/cairn/commit/18571c45ea71d0914b29233e0c7dd77ae914a0d3))
* describe the Life map view and add its screenshots ([99c8d2a](https://github.com/al-jpacho/cairn/commit/99c8d2afbfd2b5236d623d5a029e2ab04b4d78d5))
* describe the Life map view in the setup guide now that it has merged ([dbc5fe9](https://github.com/al-jpacho/cairn/commit/dbc5fe938642e2629376e4c69a118f65291626f0))
* make docs and screenshots part of every pull request that changes them ([7093d2b](https://github.com/al-jpacho/cairn/commit/7093d2b136d67cfdac91a30239dcc47723457a86))
* **readme:** point Getting started at the full setup guide ([86c7f5e](https://github.com/al-jpacho/cairn/commit/86c7f5ecb4da00815000a552f095e19844664469))
* **readme:** stop implying Cairn sends tasks to Trello ([95aded0](https://github.com/al-jpacho/cairn/commit/95aded06e7fdac1039b2a54a6de9caea3df20eca))
* retake every screenshot and GIF with the Map tab in the header ([4dbc936](https://github.com/al-jpacho/cairn/commit/4dbc936b6998087846bcdcc5b2ec01b58f0db1ad))
* run the screenshot scripts from a virtual environment on macOS ([228d015](https://github.com/al-jpacho/cairn/commit/228d015790d20aef0d53196f0f052a8825b8e0b9))
* **setup:** cover every tool Cairn connects to, in order ([52690d8](https://github.com/al-jpacho/cairn/commit/52690d8be4eaafbd07faa2787c1aab231cf44d1a))

## [0.8.0](https://github.com/al-jpacho/cairn/compare/v0.7.0...v0.8.0) (2026-12-17)


### Added

* **todoist:** file tasks by the life map: area project, goal section and labels ([8d36058](https://github.com/al-jpacho/cairn/commit/8d36058d840fa65f937ea5e415fb9decf629c411))


### Docs

* describe how tasks reach Todoist by area, goal section and labels ([d51c175](https://github.com/al-jpacho/cairn/commit/d51c175e066bf2934d5561e5be5d09fda0d4acc1))

## [0.7.0](https://github.com/al-jpacho/cairn/compare/v0.6.0...v0.7.0) (2026-12-17)


### Added

* **filing:** let File now suggest part_of and task links, undoable in Audit ([a1c36f8](https://github.com/al-jpacho/cairn/commit/a1c36f80a4c569d103615beb308305201316b96d))
* **inbox:** group Next actions by goal and area, ready tasks before blocked ones ([bb67a1d](https://github.com/al-jpacho/cairn/commit/bb67a1d8817edbf261067ef65baebe29efe8f78e))
* **inbox:** offer Set up your life map in Next actions when the vault has no areas ([936fe2e](https://github.com/al-jpacho/cairn/commit/936fe2e15177e8fbb85ecb0402d7705c0ff21a82))
* **vault-kit:** add a life-map setup skill the agent follows to draft areas and goals ([3b7100b](https://github.com/al-jpacho/cairn/commit/3b7100b30ae8024de34778aa5e208511dae4dc5c))
* **vault-kit:** add example area and goal notes and life-map filing rules ([4702e1e](https://github.com/al-jpacho/cairn/commit/4702e1e1f3c308894503b3e7a119b509f33b567a))


### Docs

* describe setting up the life map from Next actions ([9008b2f](https://github.com/al-jpacho/cairn/commit/9008b2f9685f80ad9726649265e510e88d5d4205))
* describe the life map in Next actions, File now and Audit ([c03fbac](https://github.com/al-jpacho/cairn/commit/c03fbac75caa6b49473e800dd9d0aa3dd0f8e33f))
* specify the life map properties, edges and task links ([79addcc](https://github.com/al-jpacho/cairn/commit/79addcc8d4fecf5fd1c6784ca389adc973ef93e4))

## [0.6.0](https://github.com/al-jpacho/cairn/compare/v0.5.0...v0.6.0) (2026-12-17)


### Added

* **filing:** send checklists that File now writes into notes to Todoist ([9dba431](https://github.com/al-jpacho/cairn/commit/9dba4317ef4069f16d6680f839da4fcfe667acd9))
* **inbox:** log ticked next actions on their hub ([9fa31b6](https://github.com/al-jpacho/cairn/commit/9fa31b6ddcdd3a7aeee444ba4584fadab0a8f974))


### Fixed

* **agent:** log hub entries below the Log section's intro text ([9e0a332](https://github.com/al-jpacho/cairn/commit/9e0a3324136b52e060a0d7caa9ad930bfab56527))
* **todoist:** match projects without their emoji and never guess one ([155d1d8](https://github.com/al-jpacho/cairn/commit/155d1d8d88bdd62a5a1e2cc20c3fb1ded70c67e4))


### Docs

* describe logging ticked next actions on their hub ([04bd73e](https://github.com/al-jpacho/cairn/commit/04bd73eadbe9e525255702e3e6dabab14966e142))
* describe sending File now checklists to Todoist ([c0b6556](https://github.com/al-jpacho/cairn/commit/c0b655692cf3c1651e881a78fbb98ae36b3ca849))

## [0.5.0](https://github.com/al-jpacho/cairn/compare/v0.4.0...v0.5.0) (2026-12-16)


### Added

* **filing:** run the vault's health check after File now and flag problems under Needs you ([d6e0753](https://github.com/al-jpacho/cairn/commit/d6e0753138b2f2c409b9f3b193ad0170e11e5e58))
* **inbox:** add a Next actions tab for open tasks in notes ([62ba02c](https://github.com/al-jpacho/cairn/commit/62ba02c8623302d01fcfe1df48a0f6173dea23ec))
* **inbox:** nudge to File now when the inbox has waited ([6c9d169](https://github.com/al-jpacho/cairn/commit/6c9d16984dbd73779da442da65dcb5eeae8550e0))


### Fixed

* **app:** describe filing as on demand from File now, not a daily 8:30am run ([5d9b01c](https://github.com/al-jpacho/cairn/commit/5d9b01c7c3c71c9084acd31f9b231db96a8d8194))
* **filing:** tell File now which log heading to write ([d728d66](https://github.com/al-jpacho/cairn/commit/d728d66f6cc2fb0c69d828ff7045dc32d5bac901))
* **inbox:** count only filing runs as the footer's last run ([59dad0a](https://github.com/al-jpacho/cairn/commit/59dad0a89ea484f9c8db9b8f198db85fd68ff848))


### Docs

* correct the licence in the release checklist to AGPL-3.0-only ([0bc6a58](https://github.com/al-jpacho/cairn/commit/0bc6a5807ce68f0d167e0848dac8c8b8b441b2a3))
* describe filing as on demand from File now across the docs and vault kit ([18dce5f](https://github.com/al-jpacho/cairn/commit/18dce5f8a827473427cc0a6896a486f3c0c21396))
* describe the Next actions tab ([9d3f7d1](https://github.com/al-jpacho/cairn/commit/9d3f7d1c75859c637e344cfaf03f7692d221c8e0))
* retake screenshots for the on-demand filing wording ([294e21c](https://github.com/al-jpacho/cairn/commit/294e21cedae4fbfaf05ae9eb5c5f4a323b94ebc8))

## [0.4.0](https://github.com/al-jpacho/cairn/compare/v0.3.0...v0.4.0) (2026-12-15)


### Added

* **editor:** suggest related notes while writing ([6252d0d](https://github.com/al-jpacho/cairn/commit/6252d0dfe94243656281a6d8945748e2d710a209))
* **inbox:** add Do it and Dismiss to Needs you items ([cde89b1](https://github.com/al-jpacho/cairn/commit/cde89b124b7785d46da7f946f909fb4c896abef4))


### Fixed

* **ui:** address review notes on approval cards, tabs and hints ([cd7a51d](https://github.com/al-jpacho/cairn/commit/cd7a51d98a6cc5387d56527e0fa6d9d3be25999f))


### Docs

* describe Do it, Dismiss and related notes ([344e395](https://github.com/al-jpacho/cairn/commit/344e3953fb4517a4fb5d49fbb61be2de1156e9d3))
* retake screenshots and GIFs for the review-note fixes ([efabf62](https://github.com/al-jpacho/cairn/commit/efabf62b0754777ca20836830aebbfaed3922faf))

## [0.3.0](https://github.com/al-jpacho/cairn/compare/v0.2.2...v0.3.0) (2026-12-05)


### Added

* **agent:** show where a change lands on approval cards ([c48e7b2](https://github.com/al-jpacho/cairn/commit/c48e7b27db52f71e52640df5a489d80ed9dd4810))
* **capture:** start compact and anchor the slash menu at the caret ([0fae064](https://github.com/al-jpacho/cairn/commit/0fae06455864d6ec4486269b2371b34b20f59683))
* **inbox:** surface Needs you in the footer and group hub history tabs ([82a3b91](https://github.com/al-jpacho/cairn/commit/82a3b918b9f7f89a0db8f859c04c839325423aa1))


### Docs

* retake screenshots and GIFs for the do-next UI changes ([a1bbb12](https://github.com/al-jpacho/cairn/commit/a1bbb12d2f1209a77ebcec0181d2db3fc11154d5))

## [0.2.2](https://github.com/al-jpacho/cairn/compare/v0.2.1...v0.2.2) (2026-12-05)


### Fixed

* **a11y:** fill the selected Save-as option and use tab roles on the mode switcher ([7630063](https://github.com/al-jpacho/cairn/commit/7630063ee677678382b90ac84618c53bf11b3234))
* **a11y:** raise muted text and control border contrast to WCAG AA ([733478d](https://github.com/al-jpacho/cairn/commit/733478d489f511d6d226d40e1becf30d862f9558))
* **header:** gear icon for Settings, rename the Inbox tab to Capture ([0c7d41e](https://github.com/al-jpacho/cairn/commit/0c7d41e21f2995817a3aa4ff82647825f7e612ca))
* **stats:** count inbox waiting the same way as the header and label hubs apart from notes ([23d38e7](https://github.com/al-jpacho/cairn/commit/23d38e70ff37816c307c71cb21b8ddf3fe4bb9a7))


### Docs

* retake screenshots and GIFs with the pinned clock ([fdf320e](https://github.com/al-jpacho/cairn/commit/fdf320ec0f41906d3337d5d0e994c49ced6f6ac8))
* retake screenshots for the contrast, toggle and header fixes ([672c390](https://github.com/al-jpacho/cairn/commit/672c39092900167f73f3dbbdbd2767d412fb83cc))

## [0.2.1](https://github.com/al-jpacho/cairn/compare/v0.2.0...v0.2.1) (2026-12-01)


### Docs

* add a contributor licence agreement and contributing guide ([ad010ec](https://github.com/al-jpacho/cairn/commit/ad010ec2320d838ad8601ea8654537547bc2bb15))
* relicense under AGPL-3.0-only with commercial licensing on request ([fbb2fa2](https://github.com/al-jpacho/cairn/commit/fbb2fa23b70309676d1b50e82c3ea95527ab6483))

## [0.2.0](https://github.com/al-jpacho/cairn/compare/v0.1.0...v0.2.0) (2026-12-01)


### Added

* cairn world with travel through past streaks ([#13](https://github.com/al-jpacho/cairn/issues/13)) ([ac967c0](https://github.com/al-jpacho/cairn/commit/ac967c0ed827a16092d700281b579c4194faeffc))
* full-screen Cairn build (2 Dec 01:10) and new screenshots ([#2](https://github.com/al-jpacho/cairn/issues/2)) ([85adc85](https://github.com/al-jpacho/cairn/commit/85adc85e9cd981ce2b79afc3fced6a7e043f8767))
* streak chip and grow-from-logo entry to the full-screen cairn ([#3](https://github.com/al-jpacho/cairn/issues/3)) ([bd0033b](https://github.com/al-jpacho/cairn/commit/bd0033be91e97bd0a0d5f086271f776fa379d670))


### Fixed

* header fits tight windows (build 1 Dec 21:50) and retake screenshots ([#11](https://github.com/al-jpacho/cairn/issues/11)) ([b287178](https://github.com/al-jpacho/cairn/commit/b2871788192fd0ac5b6c56415334012e88a0ccdd))


### Docs

* add initial readme ([5fab36d](https://github.com/al-jpacho/cairn/commit/5fab36d72beaed216bddcd819265ba0d28e099a3))
* retake full-screen cairn screenshots for build 1 Dec 23:40 ([#14](https://github.com/al-jpacho/cairn/issues/14)) ([8f2a0fc](https://github.com/al-jpacho/cairn/commit/8f2a0fc9ac5614ce71364e70c6c1701053bb8df1))
* switch the workflow to rebase merging with clean commits ([5269cee](https://github.com/al-jpacho/cairn/commit/5269cee378632a70a1b5a4fb92a3e9c7ce007d84))

## [0.1.0] - 2026-12-01 (build 2 Dec 00:40)

First tracked version.

### Added
- Quick capture with a global shortcut, clipboard capture, mini mode and tabs.
- Line or note saving into `INBOX.md` and `inbox/`.
- Editor: slash commands, `[[` links, tables, lists, preview, images, dictation, dates, templates.
- File now: runs the vault's filing skill with Claude, with snapshots and undo.
- Inbox hub: Waiting, Needs you, Last run, Read and Watch, Audit, This week.
- Search, Ask my vault, and an Agent whose writes wait for approval.
- Knowledge graph (2D, 3D, clusters, bridges, tag map, timeline, paths) and Stats.
- Low-poly Cairn logo with chrome finishes, opening animation, neutral default accent.
- Docs, starter vault kit, sync script and screenshot tooling.

[0.1.0]: https://github.com/al-jpacho/cairn/releases/tag/v0.1.0
