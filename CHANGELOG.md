# Changelog

## [0.5.1](https://github.com/codeonym-oss/i18n-ai/compare/v0.5.0...v0.5.1) (2026-12-18)


### Bug Fixes

* keep a test's notices until it reads them, on a slow runner too ([#134](https://github.com/codeonym-oss/i18n-ai/issues/134)) ([#135](https://github.com/codeonym-oss/i18n-ai/issues/135)) ([134420a](https://github.com/codeonym-oss/i18n-ai/commit/134420a02877a6de08e049e670e9ac355eb12728))


### Documentation

* mark the Settings page and the manage-pages story done ([#115](https://github.com/codeonym-oss/i18n-ai/issues/115)) ([#133](https://github.com/codeonym-oss/i18n-ai/issues/133)) ([674d11f](https://github.com/codeonym-oss/i18n-ai/commit/674d11ff00e923271dcbf5658358e41c86c0b78e))


### Build

* **deps-dev:** bump the dev-tools group across 1 directory with 4 updates ([#125](https://github.com/codeonym-oss/i18n-ai/issues/125)) ([6dba9da](https://github.com/codeonym-oss/i18n-ai/commit/6dba9da75a0dd7a609e23e6dd21f848c45e0ba0c))
* **deps:** bump babel from 2.18.0 to 2.19.0 ([#129](https://github.com/codeonym-oss/i18n-ai/issues/129)) ([c91406a](https://github.com/codeonym-oss/i18n-ai/commit/c91406a74867a31bd95359e73923a788c5bd162c))
* **deps:** bump httpx from 0.28.1 to 0.29.0 ([#126](https://github.com/codeonym-oss/i18n-ai/issues/126)) ([59576a8](https://github.com/codeonym-oss/i18n-ai/commit/59576a804a003ba471c17aa7add9a7215965bf86))
* **deps:** bump langchain from 1.5.2 to 1.6.0 ([#127](https://github.com/codeonym-oss/i18n-ai/issues/127)) ([e61b881](https://github.com/codeonym-oss/i18n-ai/commit/e61b881bd6b0428941d7b9f9100c0355b7591256))

## [0.5.0](https://github.com/codeonym-oss/i18n-ai/compare/v0.4.1...v0.5.0) (2026-12-17)


### Features

* add a light theme, picked from the palette and remembered ([#114](https://github.com/codeonym-oss/i18n-ai/issues/114)) ([#121](https://github.com/codeonym-oss/i18n-ai/issues/121)) ([a4b6d99](https://github.com/codeonym-oss/i18n-ai/commit/a4b6d9996869c4d98e239f3e5846b639272a96b1))
* complete locales, paths, presets and models in the shell ([#103](https://github.com/codeonym-oss/i18n-ai/issues/103)) ([#119](https://github.com/codeonym-oss/i18n-ai/issues/119)) ([6599d8f](https://github.com/codeonym-oss/i18n-ai/commit/6599d8f438da9a91d41e4f8fdcc5fa5204a8f05e))
* install providers and give their keys from a Providers page ([#113](https://github.com/codeonym-oss/i18n-ai/issues/113)) ([#117](https://github.com/codeonym-oss/i18n-ai/issues/117)) ([cdf537d](https://github.com/codeonym-oss/i18n-ai/commit/cdf537d1f3c39f86ad23b2398f5c633e00402fac))
* list the project's runs on a History page ([#109](https://github.com/codeonym-oss/i18n-ai/issues/109)) ([#120](https://github.com/codeonym-oss/i18n-ai/issues/120)) ([68418c4](https://github.com/codeonym-oss/i18n-ai/commit/68418c4aed7aa310f2f3ca67be0621655a0585bb))
* record every run, and list them with i18n-ai history ([#107](https://github.com/codeonym-oss/i18n-ai/issues/107)) ([#116](https://github.com/codeonym-oss/i18n-ai/issues/116)) ([8daeb92](https://github.com/codeonym-oss/i18n-ai/commit/8daeb92b091be193417e077ca4ed85b2022252d6))
* run every command at a prompt with i18n-ai shell ([#102](https://github.com/codeonym-oss/i18n-ai/issues/102)) ([#105](https://github.com/codeonym-oss/i18n-ai/issues/105)) ([2689ebc](https://github.com/codeonym-oss/i18n-ai/commit/2689ebcf225b12834394e969e42cdd5b8d1bf86f))
* show the recent runs and the last run's trend on Home ([#108](https://github.com/codeonym-oss/i18n-ai/issues/108)) ([#118](https://github.com/codeonym-oss/i18n-ai/issues/118)) ([90c2c34](https://github.com/codeonym-oss/i18n-ai/commit/90c2c340556a84de85ec383a5a1199e37c369c31))
* show the run defaults, the theme and the state directory on a Settings page ([#115](https://github.com/codeonym-oss/i18n-ai/issues/115)) ([#123](https://github.com/codeonym-oss/i18n-ai/issues/123)) ([47526d7](https://github.com/codeonym-oss/i18n-ai/commit/47526d7635602e8ef4625ddd869da9f02c7f9318))
* show the time left and the pace while a run goes ([#110](https://github.com/codeonym-oss/i18n-ai/issues/110)) ([#122](https://github.com/codeonym-oss/i18n-ai/issues/122)) ([dddbbc6](https://github.com/codeonym-oss/i18n-ai/commit/dddbbc6d112f73f6dc224083ce9cf0b4b2c4a93b))


### Build

* refresh the dependencies and clear the security alerts ([#101](https://github.com/codeonym-oss/i18n-ai/issues/101)) ([#104](https://github.com/codeonym-oss/i18n-ai/issues/104)) ([9c13664](https://github.com/codeonym-oss/i18n-ai/commit/9c13664c915ef2518d593b3c66a513337f2273d3))

## [0.4.1](https://github.com/codeonym-oss/i18n-ai/compare/v0.4.0...v0.4.1) (2026-11-19)


### Bug Fixes

* wait for the TUI screens to draw in the tests ([#89](https://github.com/codeonym-oss/i18n-ai/issues/89)) ([#90](https://github.com/codeonym-oss/i18n-ai/issues/90)) ([f2b9146](https://github.com/codeonym-oss/i18n-ai/commit/f2b9146cf8315e75cc096f40a9cc535b1b176716))


### Documentation

* close the picked-model ticket ([#84](https://github.com/codeonym-oss/i18n-ai/issues/84)) ([#86](https://github.com/codeonym-oss/i18n-ai/issues/86)) ([b98cb23](https://github.com/codeonym-oss/i18n-ai/commit/b98cb238b78dcbce745bcf1b60fc7ef2ff8ba903))
* close the TUI-wait ticket ([#89](https://github.com/codeonym-oss/i18n-ai/issues/89)) ([#91](https://github.com/codeonym-oss/i18n-ai/issues/91)) ([242257d](https://github.com/codeonym-oss/i18n-ai/commit/242257d95baddc8816daf6c2b191cbd3412634fa))


### Build

* **deps-dev:** bump the dev-tools group across 1 directory with 6 updates ([#88](https://github.com/codeonym-oss/i18n-ai/issues/88)) ([4fc55b9](https://github.com/codeonym-oss/i18n-ai/commit/4fc55b9391a82a8b5a511a9cd94a85af337da854))
* **deps:** bump langgraph from 1.2.19 to 1.2.20 ([#81](https://github.com/codeonym-oss/i18n-ai/issues/81)) ([d97a738](https://github.com/codeonym-oss/i18n-ai/commit/d97a7386b663544fd191204b962978ec2d363ed5))
* **deps:** bump pydantic from 2.14.2 to 2.14.3 ([#79](https://github.com/codeonym-oss/i18n-ai/issues/79)) ([7d7f81b](https://github.com/codeonym-oss/i18n-ai/commit/7d7f81b12cff29696160320fbfc61af8600af3ae))
* **deps:** bump typer from 0.27.3 to 0.29.1 ([#80](https://github.com/codeonym-oss/i18n-ai/issues/80)) ([58743ac](https://github.com/codeonym-oss/i18n-ai/commit/58743acf1762312e1ce3ae8a65dda2036c4a920a))

## [0.4.0](https://github.com/codeonym-oss/i18n-ai/compare/v0.3.0...v0.4.0) (2026-11-19)


### Features

* fallback intents to list, set, retry and accept ([#33](https://github.com/codeonym-oss/i18n-ai/issues/33)) ([#47](https://github.com/codeonym-oss/i18n-ai/issues/47)) ([e020671](https://github.com/codeonym-oss/i18n-ai/commit/e020671cabf17023628326fc213ab5d67f1955fb))
* open a full-screen TUI by default, starting with its setup screen ([#30](https://github.com/codeonym-oss/i18n-ai/issues/30)) ([#37](https://github.com/codeonym-oss/i18n-ai/issues/37)) ([3d271ba](https://github.com/codeonym-oss/i18n-ai/commit/3d271ba6067ad4922021133cbeb84665eea51756))
* open the TUI on the Aurora shell and its Home ([#68](https://github.com/codeonym-oss/i18n-ai/issues/68)) ([#74](https://github.com/codeonym-oss/i18n-ai/issues/74)) ([e9e437d](https://github.com/codeonym-oss/i18n-ai/commit/e9e437d98a0358c3e139fa75c07f65de7f3e20fa))
* plan a TUI run as a files × locales grid, with single cells turned off ([#31](https://github.com/codeonym-oss/i18n-ai/issues/31)) ([#38](https://github.com/codeonym-oss/i18n-ai/issues/38)) ([a1ec720](https://github.com/codeonym-oss/i18n-ai/commit/a1ec720318b276096882b3452d916c4aaf04d8ea))
* record the fallbacks, and translate them again ([#29](https://github.com/codeonym-oss/i18n-ai/issues/29)) ([#35](https://github.com/codeonym-oss/i18n-ai/issues/35)) ([8287930](https://github.com/codeonym-oss/i18n-ai/commit/82879300abfa327445ab8bfd7e317678ec39c2b5))
* review fallbacks on the Aurora review screen ([#72](https://github.com/codeonym-oss/i18n-ai/issues/72)) ([#82](https://github.com/codeonym-oss/i18n-ai/issues/82)) ([96172e5](https://github.com/codeonym-oss/i18n-ai/commit/96172e5fce853a50f2ac699d18f0252609e5feda))
* review the fallbacks in the TUI ([#33](https://github.com/codeonym-oss/i18n-ai/issues/33)) ([#48](https://github.com/codeonym-oss/i18n-ai/issues/48)) ([adadda6](https://github.com/codeonym-oss/i18n-ai/commit/adadda6544eb0b4592a8d915680ce7fcb36fd1fa))
* search commands, locales and files in the Aurora palette ([#73](https://github.com/codeonym-oss/i18n-ai/issues/73)) ([#83](https://github.com/codeonym-oss/i18n-ai/issues/83)) ([7a5557a](https://github.com/codeonym-oss/i18n-ai/commit/7a5557ab0824299ca0392cfabccba32572c48a1a))
* set up a TUI run as the Aurora wizard ([#69](https://github.com/codeonym-oss/i18n-ai/issues/69)) ([#75](https://github.com/codeonym-oss/i18n-ai/issues/75)) ([6975810](https://github.com/codeonym-oss/i18n-ai/commit/6975810eb7a470067648fdf24ea74428756cc1cf))
* show a TUI run live on the Aurora run screen ([#71](https://github.com/codeonym-oss/i18n-ai/issues/71)) ([#77](https://github.com/codeonym-oss/i18n-ai/issues/77)) ([c5f2a15](https://github.com/codeonym-oss/i18n-ai/commit/c5f2a1578729eb72dfe0b56d1686bd1f65f06b26))
* show a TUI run's plan as Aurora cells with an inspector ([#70](https://github.com/codeonym-oss/i18n-ai/issues/70)) ([#76](https://github.com/codeonym-oss/i18n-ai/issues/76)) ([9e3e354](https://github.com/codeonym-oss/i18n-ai/commit/9e3e3541a3ba561c461ca82a0c1c310d61fd35b7))
* watch a TUI run live, retries and failures included ([#32](https://github.com/codeonym-oss/i18n-ai/issues/32)) ([#39](https://github.com/codeonym-oss/i18n-ai/issues/39)) ([a9fc741](https://github.com/codeonym-oss/i18n-ai/commit/a9fc7418eec2f5d78d664041538401801fba29c6))


### Bug Fixes

* drop the fallback record's entries whose target is gone ([#62](https://github.com/codeonym-oss/i18n-ai/issues/62)) ([#63](https://github.com/codeonym-oss/i18n-ai/issues/63)) ([732f8a6](https://github.com/codeonym-oss/i18n-ai/commit/732f8a6b14c5372ccdd4ad1030aa57584e38eaef))
* keep the picked model when a key is given in the TUI's setup ([#84](https://github.com/codeonym-oss/i18n-ai/issues/84)) ([#85](https://github.com/codeonym-oss/i18n-ai/issues/85)) ([8fdbcf9](https://github.com/codeonym-oss/i18n-ai/commit/8fdbcf91d00ef292f54b4b50fbd430f7b67a4d5f))


### Documentation

* close the full-screen TUI story ([#15](https://github.com/codeonym-oss/i18n-ai/issues/15)) ([#49](https://github.com/codeonym-oss/i18n-ai/issues/49)) ([597cfad](https://github.com/codeonym-oss/i18n-ai/commit/597cfadd7540b47a635ae5857aec3335dcb806b8))
* close the stale-record follow-up, note the review's scan ([#62](https://github.com/codeonym-oss/i18n-ai/issues/62)) ([#64](https://github.com/codeonym-oss/i18n-ai/issues/64)) ([15b3adc](https://github.com/codeonym-oss/i18n-ai/commit/15b3adc202541246e2b52853f2da38daaeb20b1c))


### Build

* clear the remaining Dependabot alerts, the Laravel example and virtualenv ([#58](https://github.com/codeonym-oss/i18n-ai/issues/58)) ([#59](https://github.com/codeonym-oss/i18n-ai/issues/59)) ([27a95d1](https://github.com/codeonym-oss/i18n-ai/commit/27a95d110cf3a0168429bb965e7a3ef81442f0c8))
* **deps-dev:** bump the dev-tools group with 3 updates ([#41](https://github.com/codeonym-oss/i18n-ai/issues/41)) ([3d24276](https://github.com/codeonym-oss/i18n-ai/commit/3d24276820c979ec0ca80ebea55b815f242ed19d))
* **deps-dev:** bump the dev-tools group with 4 updates ([#53](https://github.com/codeonym-oss/i18n-ai/issues/53)) ([ca5ff6c](https://github.com/codeonym-oss/i18n-ai/commit/ca5ff6cb88b89ef39922efa54a0129eb11f5a0da))
* **deps:** bump langchain from 1.4.6 to 1.4.7 ([#42](https://github.com/codeonym-oss/i18n-ai/issues/42)) ([5ae274b](https://github.com/codeonym-oss/i18n-ai/commit/5ae274bfefc03858363199d03bd6d7d4e84438ad))
* **deps:** bump langchain from 1.4.7 to 1.4.8 ([#57](https://github.com/codeonym-oss/i18n-ai/issues/57)) ([e394e82](https://github.com/codeonym-oss/i18n-ai/commit/e394e8260a23705210a2e440052488fb37b1b304))
* **deps:** bump langchain-core from 1.6.12 to 1.7.0 ([#43](https://github.com/codeonym-oss/i18n-ai/issues/43)) ([3615012](https://github.com/codeonym-oss/i18n-ai/commit/3615012335be13688e4550af30aa79ea63158c60))
* **deps:** bump langchain-core from 1.7.0 to 1.7.4 ([#55](https://github.com/codeonym-oss/i18n-ai/issues/55)) ([533aff1](https://github.com/codeonym-oss/i18n-ai/commit/533aff1ad08bb4e982247715058f45ed31977762))
* **deps:** bump langgraph from 1.2.16 to 1.2.18 ([#44](https://github.com/codeonym-oss/i18n-ai/issues/44)) ([44202cb](https://github.com/codeonym-oss/i18n-ai/commit/44202cbe05ecd2b45203467205b0561169b04cf5))
* **deps:** bump langgraph from 1.2.18 to 1.2.19 ([#56](https://github.com/codeonym-oss/i18n-ai/issues/56)) ([bae9701](https://github.com/codeonym-oss/i18n-ai/commit/bae970188364012a32c2b53b4ffe5e1ab5fd8c5f))
* **deps:** bump pydantic from 2.14.1 to 2.14.2 ([#54](https://github.com/codeonym-oss/i18n-ai/issues/54)) ([f5887d8](https://github.com/codeonym-oss/i18n-ai/commit/f5887d8ee267902a1634edacb08608fd34571de3))
* raise the example manifests' dependency floors past known vulnerabilities ([#50](https://github.com/codeonym-oss/i18n-ai/issues/50)) ([#51](https://github.com/codeonym-oss/i18n-ai/issues/51)) ([79b7edf](https://github.com/codeonym-oss/i18n-ai/commit/79b7edfcb8186ecaa84e9e0c0ba7fb88f620e882))

## [0.3.0](https://github.com/codeonym-oss/i18n-ai/compare/v0.2.0...v0.3.0) (2026-10-23)


### Features

* translate Laravel's JSON locales, keeping their :name placeholders ([#17](https://github.com/codeonym-oss/i18n-ai/issues/17)) ([#27](https://github.com/codeonym-oss/i18n-ai/issues/27)) ([63e1615](https://github.com/codeonym-oss/i18n-ai/commit/63e161584aba5c1ebc34402a6b013360098608e3))

## [0.2.0](https://github.com/codeonym-oss/i18n-ai/compare/v0.1.0...v0.2.0) (2026-10-23)


### Features

* ask for whatever a run is missing, at a terminal ([#13](https://github.com/codeonym-oss/i18n-ai/issues/13)) ([#18](https://github.com/codeonym-oss/i18n-ai/issues/18)) ([b521c51](https://github.com/codeonym-oss/i18n-ai/commit/b521c51fa5680e4474594266e26999e667fcba67))
* detect the project's i18n library and preset its tree ([#17](https://github.com/codeonym-oss/i18n-ai/issues/17)) ([#24](https://github.com/codeonym-oss/i18n-ai/issues/24)) ([2a5774f](https://github.com/codeonym-oss/i18n-ai/commit/2a5774ff475ab577268372ac3b97644d85e426b7))
* keep provider API keys in the system keyring ([#14](https://github.com/codeonym-oss/i18n-ai/issues/14)) ([#19](https://github.com/codeonym-oss/i18n-ai/issues/19)) ([acea45f](https://github.com/codeonym-oss/i18n-ai/commit/acea45f6dda96297b8fb8c9d18c073668c5e9c99))
* read and write Flutter's ARB locales ([#16](https://github.com/codeonym-oss/i18n-ai/issues/16)) ([#21](https://github.com/codeonym-oss/i18n-ai/issues/21)) ([233a65d](https://github.com/codeonym-oss/i18n-ai/commit/233a65d0a0b788a325be2ec1a1717b2ba2de9c44))
* read and write gettext PO catalogs ([#16](https://github.com/codeonym-oss/i18n-ai/issues/16)) ([#22](https://github.com/codeonym-oss/i18n-ai/issues/22)) ([efd03dd](https://github.com/codeonym-oss/i18n-ai/commit/efd03dd415f2a909d524b0639fa1c9f0a420b41f))
* read and write XLIFF 1.2 and 2.0 files ([#16](https://github.com/codeonym-oss/i18n-ai/issues/16)) ([#23](https://github.com/codeonym-oss/i18n-ai/issues/23)) ([3c68407](https://github.com/codeonym-oss/i18n-ai/commit/3c68407b824913ddf688aa981d9f30da386bb328))
* read and write YAML locales ([#16](https://github.com/codeonym-oss/i18n-ai/issues/16)) ([#20](https://github.com/codeonym-oss/i18n-ai/issues/20)) ([9ffa586](https://github.com/codeonym-oss/i18n-ai/commit/9ffa586f89dc420d150730f4e31ca38487147908))


### Build

* **deps-dev:** update uv-build requirement from &lt;0.13,&gt;=0.8.22 to &gt;=0.8.22,&lt;0.14 in the dev-tools group ([#3](https://github.com/codeonym-oss/i18n-ai/issues/3)) ([fd8c906](https://github.com/codeonym-oss/i18n-ai/commit/fd8c9068a2f941111da8751466f8ae9628b220c6))

## 0.1.0 (2026-10-22)


### Features

* generate locales with LangGraph agents through any LangChain provider ([#5](https://github.com/codeonym-oss/i18n-ai/issues/5)) ([#9](https://github.com/codeonym-oss/i18n-ai/issues/9)) ([e3d01a5](https://github.com/codeonym-oss/i18n-ai/commit/e3d01a5461c667cfa56c97ad5bfcfb704f78ff92))
* precheck a locale tree with i18n-ai scan ([#4](https://github.com/codeonym-oss/i18n-ai/issues/4)) ([#8](https://github.com/codeonym-oss/i18n-ai/issues/8)) ([a738b75](https://github.com/codeonym-oss/i18n-ai/commit/a738b75de4cb89e9df8110702b5259fe813c55c9))
* the locale domain, with placeholders, schemas and the rules ([#2](https://github.com/codeonym-oss/i18n-ai/issues/2)) ([#7](https://github.com/codeonym-oss/i18n-ai/issues/7)) ([32f4860](https://github.com/codeonym-oss/i18n-ai/commit/32f48604b03bfe3e9da1e3d8161e99ff3334e16f))


### Documentation

* the guide, the command reference and the architecture ([#6](https://github.com/codeonym-oss/i18n-ai/issues/6)) ([#10](https://github.com/codeonym-oss/i18n-ai/issues/10)) ([d0b5e92](https://github.com/codeonym-oss/i18n-ai/commit/d0b5e9239aa2a2b0a89042a003f6bfec0acd0949))


### Build

* set up the project with the codeonym-oss tooling ([5b651e9](https://github.com/codeonym-oss/i18n-ai/commit/5b651e9c456323b3c4188d117d9cc7881a01ac24))
