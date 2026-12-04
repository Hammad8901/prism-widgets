# Prism: desktop widgets that match your wallpaper

**35 clean, modern Rainmeter widgets whose colours follow your wallpaper automatically.** Change the wallpaper, and within seconds every widget picks up its colours.

Prism follows the rules shared by the best-loved desktop setups (Mond, JaxCore's Plainext, the r/Rainmeter favourites): **one centrepiece, lots of breathing room, one font family**, with text sitting straight on the wallpaper. So there's one main style on screen at a time, plus any small side widgets you choose.

## What's included

**19 main styles** (one at a time). Right-click → *Next style* to flip through them.

| | | |
|---|---|---|
| **Halo**: spaced weekday headline | **Plain**: oversized clock | **Stack**: bold stacked date |
| **Ghost**: ghost hour, solid minutes | **Editorial**: magazine serif | **Neon**: glowing neon tubes |
| **WordClock**: "it's quarter past five" | **Tall**: tall condensed digits | **Horizon**: one elegant line |
| **Orbit**: orbiting arcs clock | **Analog**: minimal analogue face | **Concentric**: activity-ring time |
| **Greeting**: "Good evening, *you*." | **Retro**: glowing CRT terminal | **Pixel**: 8-bit arcade |
| **Binary**: binary (BCD) clock | **Glass**: frosted card with calendar | **Rings**: clock + CPU/GPU/RAM/disk rings |
| **Terminal**: cyber HUD system readout | | |

**12 side widgets** (switch on as many as you like): clock pill, day/week/month/year progress, CPU graph, network speed, capsule gauges, usage bars, this week, uptime, storage, seconds ring, days left this year, and a 24-hour timeline.

**4 more**: month calendar, quote of the day, world clock and a sticky note.

## How light is it?

Prism is built to cost almost nothing while you work or game:

| | Usage |
|---|---|
| CPU | **about 0.2%** of the whole processor (Rainmeter, one widget showing) |
| Memory | **about 80 MB** for Rainmeter plus **about 20 MB** for the colour watcher. On a 16–32 GB PC that's well under 1% of your RAM. |
| Updates | once a second. Text-only styles barely do any work. |
| Colour watcher | runs at *idle* priority and only wakes when your wallpaper file changes. It checks a timestamp every few seconds and doesn't read the image until it changes. |

## What you need

- **Windows 10 or 11**
- **[Rainmeter](https://www.rainmeter.net) 4.5+.** The installer offers to install it for you with `winget`.
- **Python 3.10+** ([python.org](https://www.python.org/downloads/), tick *"Add python.exe to PATH"*). It's only used to read colours from your wallpaper and to build the widgets.

## Install

1. **Download this repo** (*Code → Download ZIP*, or `git clone`) and put it somewhere permanent, such as `C:\Tools\prism`. Rainmeter reads the widgets from this folder, so don't leave it in Downloads.
2. **Double-click `install.cmd`.** No admin rights needed.
3. **Answer two optional questions:** your first name (for the Greeting widget) and your city (for the World Clock). Press Enter to skip either.
4. **Done.** Press **Win + D**: **Halo** is on your desktop, in your wallpaper's colours.

What the installer does, all inside this folder:

- **Rainmeter:** checks it's installed, and offers to install it with `winget` if not.
- **Python environment:** creates `.venv` with Pillow, which reads the wallpaper's colours.
- **Fonts:** downloads 20 free fonts from Google Fonts (SIL Open Font License) into `Prism\@Resources\Fonts`.
- **Builds the 35 widgets** sized for your screen scaling (100%, 125%, 150%…).
- **Sharper text on scaled screens:** if your scaling is above 100%, marks Rainmeter as DPI-aware, so text is sharp instead of stretched.
- **Links the `Prism` folder into Rainmeter's skins folder.** It creates a link (a junction), not a copy.
- **Login tasks:** adds **Prism Rainmeter** and **Prism Palette** to Task Scheduler, so everything comes back after a restart. It doesn't depend on the Windows "startup apps" toggle.

## Using it

| You want to… | Do this |
|---|---|
| Switch the main style | Right-click the widget → **Next style** / **Previous style** |
| See and pick from everything | Right-click → **Gallery (all widgets)…**. Click a main style to switch, or click side widgets to show or hide them. |
| Move a widget | Drag it. Rainmeter remembers the spot. |
| Put it back where it was | Right-click → **Reset position** |
| Make it bigger or smaller | Scroll the mouse wheel over it. Middle-click resets the size. |
| Recolour right now | Right-click → **Recolour from wallpaper now** (it also happens automatically) |
| Close a side widget | Right-click it → **Close this widget** |
| Edit the sticky note | Double-click it (opens Notepad) |

## Personalise

Your personal settings live in **`prism_user.json`**. Git ignores this file, so your name never ends up in the repo:

```json
{ "name": "Alex", "home_city": "Berlin", "scale": 1.5 }
```

After editing it, run `.venv\Scripts\python.exe build_styles.py` and right-click a widget → **Rainmeter → Refresh all**.

- **Your own world-clock cities:** add `"world_cities": [["PARIS", "1"], ["SYDNEY", "11"]]`. The number is the UTC offset in hours.
- **Changing a design:** most widgets are generated by `build_styles.py` (and `build_rings.py`). Each style is one small Python function using a few helpers (`text()`, `shape_meter()`, `arc()`). Edit the function and run the script again. **Halo, Plain, Glass and Terminal** are hand-written `.ini` files in `Prism/Home`.

## Troubleshooting

- **Widget gone after a restart.** Open Task Scheduler and check that **Prism Rainmeter** and **Prism Palette** are enabled. The watcher switches Prism back on at login if Rainmeter forgot it.
- **Widget gone right now.** Right-click Rainmeter's tray icon → **Skins → Prism → Home** → choose a style. Or run `install.cmd` again; it's safe to re-run.
- **Text blurry, or widgets too big or small.** Run `install.cmd` again after changing Windows scaling, or scroll over the widget to resize it.
- **Colours don't change with the wallpaper.** Make sure **Prism Palette** is running in Task Scheduler. Slideshows and wallpaper apps that write the normal Windows wallpaper are picked up. Live or video wallpapers that don't update the Windows wallpaper aren't.
- **Desktop icons cover a widget.** Drag the widget, or move the icons.

## Uninstall

Double-click **`uninstall.cmd`**. It closes the widgets and removes the login tasks and the Rainmeter link. Run `uninstall.ps1 -RemoveFiles` to also delete `.venv`, the fonts and generated files. Rainmeter itself stays installed.

## How it works

- **`palette.py`** reads Windows' cached copy of your wallpaper (`%APPDATA%\Microsoft\Windows\Themes\TranscodedWallpaper`). It reduces the image to 14 colours and picks the most vivid, common ones as accents. It also checks whether the wallpaper is light or dark, and switches to dark text on bright wallpapers. It writes `palette.inc` and asks Rainmeter to refresh, but only when the colours actually changed.
- **`build_styles.py`** writes every widget from one catalogue and generates the navigation script (`lua/nav.lua`), the right-click menus and the Gallery.
- **Progress rings** are full circles drawn as one rounded dash whose length is the value. That keeps them perfectly centred at any size.

## Credits and licence

- Built on [Rainmeter](https://www.rainmeter.net) (GPL-2.0, installed separately).
- Fonts from [Google Fonts](https://fonts.google.com) under the SIL Open Font License. They're downloaded at install, not included in this repo.
- Inspired by the Rainmeter community: Mond, JaxCore (Plainext, ModularClocks) and the r/Rainmeter showcase.
- This project: MIT licence, see `LICENSE`.
