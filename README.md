# openQ4 for Nintendo Switch

**Quake 4 on the Nintendo Switch.** A port of the [openQ4](https://github.com/themuffinator/openQ4) engine and single-player game libraries to the Switch homebrew platform (devkitA64 / libnx), built around your own retail Quake 4 data.

[![Platform](https://img.shields.io/badge/platform-Nintendo%20Switch-e60012.svg)](#requirements)
[![Status](https://img.shields.io/badge/status-1.2.0-d97a1f.svg)](#status)
[![Licensing](https://img.shields.io/badge/Licensing-GPL%20engine%20%7C%20SDK%20game%20code-blue.svg)](LICENSING.md)

> [!IMPORTANT]
> This repository contains **no Quake 4 game data**. You need your own legitimate copy of Quake 4 (Steam or GOG) and you copy its files to your own console. Nothing from the retail game is distributed here.

- [Status](#status)
- [Requirements](#requirements)
- [Installation](#installation)
- [Playing](#playing)
- [Known limitations](#known-limitations)
- [Building from source](#building-from-source)
- [Repository layout](#repository-layout)
- [Credits](#credits)
- [Licence](#licence)
- [Кратко по-русски](#кратко-по-русски)

---

## Status

The single-player campaign is playable and saves and loads work. This is the 1.2.0 release line of the Switch port, on the `main` branch. The `switch` branch is used for testing, and `upstream-main` keeps the state of the repository before the port.

**New in 1.2.0:** updated to openQ4 0.14.1, with LAN and direct server connections, faster settings transitions, a lighter weapon wheel and the classic crosshair on Switch. Heavy fights can still slow down.

**The Awakening launches but is currently unplayable on Switch.** The opening has animation defects and severe frame-rate drops after control passes to the player. To try it, place your own `q4xbase` content next to `q4base`.

What came in 1.1.1: **controller vibration** (rumble) on hits and shots, through the HID vibration of the Switch controllers. Vibration works with the controller you play with; it has been tried with an 8BitDo Lite 2 on a Switch Lite, not yet with a Joy-Con pair or a Pro Controller. Strength and on/off are in **Game Options -> Controller**.

What came in 1.1.0: **touch screen** support in the menus, a cleaned-up settings menu (options a console cannot use are gone), and **local multiplayer with bots**.

**What was tested:** the first three levels, on a Switch Lite in handheld mode, with a CPU clock of **1785 MHz**, a GPU clock of **460 MHz** and a RAM clock of **1600 MHz**. Later levels have not been played through yet. **In heavy fights the frame rate drops a lot**, well below 30 FPS in the worst moments.

| Area | State |
| --- | --- |
| Single-player campaign | Playable, saves and loads work |
| Rendering | OpenGL ES 3.0 renderer (Mesa/nouveau), render thread overlapping game logic, NEON-accelerated skeletal model and culling code |
| Frame rate | Around 45 FPS median on the first levels at the clocks above; **heavy fights have strong frame-rate drops** |
| Audio | OpenAL Soft on top of the audio renderer (`audren`), 48 kHz stereo |
| Input | Handheld, Joy-Con and Pro Controller; **gyro aiming**; **vibration** on hits and shots (new); **touch screen in the menus**; system on-screen keyboard for text fields (save names, player name) |
| Multiplayer | Local games with bots, LAN discovery and direct connections to compatible servers |

---

## Requirements

- A Nintendo Switch with custom firmware that runs homebrew (for example Atmosphère) and the Homebrew Menu (`hbmenu`).
- **Launch in title takeover mode**: start `hbmenu` by holding **R** while opening a game, not through the Album applet. Applet mode gives the application far too little memory for Quake 4.
- **CPU overclock to 1785 MHz or higher.** The game is CPU-bound, so the stock 1020 MHz is not enough for a comfortable frame rate. Use an overclocking tool such as Horizon OC; the game never changes clocks itself.
- GPU and RAM overclocking is **optional**. The GPU is mostly idle in this port and the stock memory clock works.
- 4 GB of RAM is what the console has; the game uses most of what it is given. Do not run other memory-hungry homebrew in the background.
- An SD card with a few GB free.
- A legitimate copy of Quake 4 (its `q4base` folder).

---

## Installation

The game lives in `sdmc:/switch/openQ4/`:

```text
sdmc:/switch/openQ4/
├── openQ4.nro            the application
├── q4base/               your retail Quake 4 data (pak001.pk4 ... pak0xx.pk4 and the rest of the folder)
└── baseoq4/
    ├── mod.json          required manifest from the matching build
    ├── pak0.pk4
    ├── pak1.pk4
    ├── pak2.pk4
    └── openQ4Config.cfg  the tested settings file from the release (recommended, see below)
```

> [!TIP]
> **Use the tested settings file.** Every release has an `openQ4Config.cfg` attached. It is the
> configuration the port was tested with: stick dead zone, look curve and sensitivity, volume
> levels, the button layout and the other menu options. Copy it to
> `sdmc:/switch/openQ4/baseoq4/` **before the first start** (or replace your own file; keep a
> copy if you changed settings). It contains no personal data: the player name is the default
> `Player`.

1. Copy `openQ4.nro` to `sdmc:/switch/openQ4/`.
2. Copy the `q4base` folder from your Quake 4 installation next to it.
3. Copy `mod.json` and the openQ4 packs from `build-host/baseoq4/` into `baseoq4/`.
   For a fresh install, see [Building from source](#building-from-source).
   When upgrading from 1.1.1 to 1.2.0, replace `mod.json` and `pak0.pk4` with the
   files built from `v1.2.0`. Keep your existing `pak1.pk4` and `pak2.pk4`.
   [Already have the packs but no manifest?](docs/installation.md#1-sd-card-layout)
4. Copy `openQ4Config.cfg` from the release into `baseoq4/` (recommended).
5. Start `hbmenu` in title takeover mode and launch **openQ4**.

Settings, saves and the log are written inside `baseoq4/` and next to the application (`log.txt`). If something goes wrong, `log.txt` is the file to attach to a bug report.

---

## Playing

### Controls

The sticks move and look, and the triggers and buttons follow the standard Quake 4 controller layout. Every binding can be checked and changed in **Settings -> Controls**.

### Gyro aiming

Gyro aiming adds the motion of the console (or of the connected controller) to the stick look, so you can fine-tune your aim by turning the console. The sticks keep working at the same time.

1. Open **Settings -> Game Options -> Controller**.
2. Switch **Gyro aiming** on.
3. Adjust **Gyro sensitivity** to taste.

It only applies during gameplay, never in menus.

### Touch screen

In handheld mode the menus (main menu, settings, pause menu, save and load) can be
used by touch: tap a button or a row. The touch screen does not move the view during
gameplay.

### Local multiplayer with bots

Open **Multiplayer**, create a server (choose the game type and the map) and add bots in
**Advanced Options** (Bots and Bot Skill). The game starts the server on the console and
you play against the bots. Joining other servers is not available yet.

Changing between the single-player campaign and multiplayer **restarts the application**
(about 20 seconds): the game closes and starts again by itself with the right mode, then
loads the map. The game always starts in single player.

### On-screen keyboard

When a text field needs input (for example the name of a save game) the system software keyboard opens. Type the name, confirm, and the field is confirmed as well.

### Settings worth knowing

- **Game Options -> Controller**: stick layout and dead zone, look sensitivity and curve, gyro aiming and sensitivity, rumble.
- **System**: resolution and quality options. The defaults are tuned for the Switch.

---

## Known limitations

- **Multiplayer compatibility.** Use a compatible server with pure mode disabled. Switching between single player and multiplayer restarts the application. See the [roadmap](docs/roadmap.md) for pending network and Arena testing.
- **Closing the game takes a while.** Shutdown is complete and safe, just not instant.
- **Heavy fights drop the frame rate a lot.** Large fights with many enemies and effects can fall well below 30 FPS; exploring is usually well above that. Higher CPU clocks help.
- **Overclocking is up to you.** The application never requests clock changes. A CPU clock of 1785 MHz or more is needed.
- Features that need a PC (VR, external editors, level compilers' GUI tools) are not included.
- Memory is tight: if you see the game close during a very long session, restart it.

---

## Building from source

The full guide is in [BUILDING.md](BUILDING.md). In short, on Linux with devkitPro (devkitA64, libnx, `switch-mesa`, `switch-openal-soft`) and Meson installed:

```bash
meson setup build-host --buildtype release
ninja -C build-host
python3 tools/switch/gen_ninja.py --host-build build-host --out build-switch
ninja -C build-switch        # produces build-switch/openQ4.nro
```

The host build puts the required `mod.json` and content packs in `build-host/baseoq4/`. Release builds contain no diagnostics; `--diag` turns on the development profiler, audio tests and timing lines.

More documentation: [installation](docs/installation.md), [performance](docs/performance.md), [troubleshooting](docs/troubleshooting.md), the [roadmap](docs/roadmap.md) and [technical notes](TECHNICAL.md).

---

## Repository layout

| Path | Contents |
| --- | --- |
| `src/` | Engine, renderer, single-player game, UI |
| `src/sys/switch/` | Switch platform layer: libnx services, SDL3 video, joystick (with gyro), audio and libc shims |
| `src/renderer/GLES/`, `src/renderer/GLES_D3/` | OpenGL ES renderer and the render thread |
| `tools/switch/` | NRO generator and analysis scripts |
| `content/baseoq4/` | openQ4 content that becomes `baseoq4/pak*.pk4` |
| `docs/` | User documentation (`docs/dev/` holds provenance records and the UI reference used by build tools) |
| `LICENSES/`, `LICENSING.md` | Licence texts and the licensing overview |

---

## Credits

- **id Software** and **Raven Software** for Quake 4, and for releasing the engine and SDK sources.
- **[themuffinator](https://github.com/themuffinator) and the openQ4 contributors** for the openQ4 engine and game libraries this port is built on.
- **devkitPro**, **libnx**, **switch-mesa** (nouveau) and the wider Switch homebrew community.
- **SDL**, **OpenAL Soft**, **stb_vorbis**, **libjpeg** and the other third-party libraries listed in [LICENSES](LICENSES/).

---

## Licence

openQ4 contains components under different licences. The engine is covered by the GNU GPL version 3; the SDK-derived game libraries are under the Quake 4 SDK Limited Use License Agreement. See [LICENSING.md](LICENSING.md) for the full overview. Quake 4 game data is not included and is not licensed by this repository.

---

## Кратко по-русски

**openQ4 для Nintendo Switch** это порт движка openQ4 и одиночной игры Quake 4 на Switch (homebrew). Игровые данные в репозитории **не** лежат: нужна своя лицензионная копия Quake 4.

**Установка:** скопируйте `openQ4.nro` в `sdmc:/switch/openQ4/`, рядом положите папку `q4base` из вашей копии игры и скопируйте `mod.json` и пакеты openQ4 из `build-host/baseoq4/` в `baseoq4/`. Если не хватает только `mod.json`, см. [инструкцию для версии 1.2.0](docs/installation.md#1-sd-card-layout). Запускайте `hbmenu` в режиме перехвата игры (удерживая **R** при запуске игры), а не через альбом.

**Что есть:** одиночная кампания, локальный мультиплеер с ботами, отрисовка на OpenGL ES, звук через `audren`, управление геймпадом, **гироскоп для прицеливания** (Настройки -> Game Options -> Controller), экранная клавиатура системы для ввода имён сохранений.

**Новое в 1.2.0:** обновление до openQ4 0.14.1, поиск серверов по LAN и прямое подключение, более быстрые переходы в настройках, облегчённое колесо оружия и обычный прицел. При обновлении замените `openQ4.nro` файлом из релиза, а `baseoq4/mod.json` и `baseoq4/pak0.pk4` соберите из исходников `v1.2.0`.

**The Awakening запускается, но пока неиграбельно на Switch.** Во вступлении есть проблемы с анимацией, а после передачи управления сильно падает FPS. Для запуска нужна своя папка `q4xbase` рядом с `q4base`.

**В 1.1.1:** **вибрация геймпада** при попаданиях и выстрелах (проверена на 8BitDo Lite 2 на Switch Lite; Joy-Con и Pro Controller пока не пробовались). Сила и включение в Game Options -> Controller.

**В 1.1.0:** управление **сенсорным экраном** в меню, упрощённое меню настроек (убраны пункты, которых нет на консоли) и **локальный мультиплеер с ботами** (меню Multiplayer, боты в Advanced Options). Переход между кампанией и мультиплеером перезапускает приложение (около 20 секунд), игра запускается сама.

**Сетевая игра:** подключение к совместимым серверам без pure-режима. Запуск выделенного сервера на Switch не поддерживается.

**Требования к разгону:** нужен разгон процессора до **1785 МГц и выше**; видеокарту и память разгонять необязательно. **Тестировалось:** первые 3 уровня на частотах 1785 / 460 / 1600 МГц (CPU / GPU / RAM). **В тяжёлых боях сильные просадки FPS.**

**Известные особенности:** выход из игры занимает некоторое время.

**Рекомендуется:** к каждому релизу приложен проверенный файл настроек `openQ4Config.cfg`. Скопируйте его в `sdmc:/switch/openQ4/baseoq4/` до первого запуска (личных данных в нём нет).

**Сборка:** см. раздел [Building from source](#building-from-source) (devkitPro, meson, `tools/switch/gen_ninja.py`).
