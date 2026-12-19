# Galerians: Ash Recomp

[![Windows preview 0.1.1](https://img.shields.io/badge/Windows_preview-v0.1.1-blue)](https://github.com/desmou/GARecomp/releases/tag/v0.1.1)
[![GPL-3.0-only](https://img.shields.io/badge/license-GPL--3.0--only-blue)](LICENSE)

**Galerians: Ash** for PlayStation 2 runs natively on PC using a copy you build from your own disc, at up to 4K and 240 frames per second, with optional HDR. Windows x64 is the supported platform for this preview; an experimental [Linux version](#linux) builds the game with your distribution's own compiler. [Download the Windows launcher](https://github.com/desmou/GARecomp/releases/download/v0.1.1/Galerians-Ash-Recomp-Windows-x64.exe) · [Linux archive](https://github.com/desmou/GARecomp/releases/download/v0.1.1/Galerians-Ash-Recomp-v0.1.1-Linux-x64.tar.gz) · [0.1.1 release notes](release/notes-0.1.1.md)

> **USA PlayStation 2 disc required.** Use an `.iso` image of your own disc, serial `SLUS-20560`. Convert a CHD or CSO copy to ISO first. The launcher contains no game data.

## What you need

An Intel or AMD x64 PC with Windows 10 or 11, a graphics card with a Direct3D 12 driver, a writable install folder and about 2 GB free beyond your disc image. First setup needs internet: the launcher downloads its own compiler and build tools (about 350 MB) and compiles the game on your PC. Nothing else has to be installed.

## Set it up

### 1. Install the game

1. Open **Galerians-Ash-Recomp-Windows-x64.exe** and click **Choose ISO…** when you’re ready to select your disc image.
2. Choose **Standard** for a Start menu shortcut and account-based saves, or **Portable** to keep the game and saves together. Select a writable folder and click **Install**.
3. Let the launcher check the disc and build the game. The status line names the current step, and **Build & updates → Open Log** shows the details. The small programs the game draws its 3D with (its vector programs) are taken from the boot program on your disc, so the build does not have to play the game; compiling the game is the longest step.

The installation keeps your disc image available to the game: as a link that takes no extra space when the image is on the same drive, or as a copy (another 4.5 GB) when it is on a different one.

**Using RecompLauncher.** Extract the Windows x64 ZIP to a library folder, keeping the EXE and `recomplauncher.json` together. In RecompLauncher, enable **Settings → Developers → Developer tools**, then choose **Add a build** and select that folder. In Easy Setup, choose your USA disc image and start the build. Play opens the game directly, including offline after setup.

Managed saves and settings live under `recompdata` in that library folder. For a local **Add a build** entry, copy `recompdata/Memory Cards/galerians.ps2` and `recompdata/keys.ini` to back them up. The disc image has 4,532,961,280 bytes and CRC32 `5524c811`. An image of another size is accepted when the game program on it is the retail one.

### 2. Check the installation

The Home button changes to **Play** when the game is ready. After playing and saving, a Portable installation contains these files.

```text
Galerians Ash Recomp.exe
portable.txt                  Marks the folder as Portable
Data/
  Installations/              Built game
  Tools/                      Compiler and build tools
  Source/                     The launcher's own files, unpacked from it
  Memory Cards/galerians.ps2  Memory card
  keys.ini                    Keys and graphics settings
  launcher.ini                The launcher's window setting
  states/                     Quick saves
  logs/                       The launcher's and the game's logs
```

### 3. Play

Press **Play**. The installed game can run offline. Save to the memory card from the game's own menus as on the console, or press **F5** for a quick save of the whole game and **F8** to load it.

On the title screen the cursor starts on **Load Game**; press **Up** for **New Game**.

### If something goes wrong

- If the disc is rejected, the launcher says what it found. It accepts the USA disc `SLUS-20560` with its original game program, in `.iso` form.
- If the build stops, open **Build & updates → Open Log**; the reason is at the end. Choose the image again to retry. Tools already downloaded are kept.
- If a download fails, check the connection and any security software that blocks downloads from GitHub, python.org or frippery.org, then retry.
- If setup says a folder’s path is too long, move the game folder nearer the drive root, such as `C:\Games`, and set it up again.
- If a scene stutters the first time you see it, the game met a vector program that setup did not know and compiled it on the spot. It is kept for the next time; **Build & updates → Rebuild game** builds everything recorded so far into the game.
- If the picture cannot keep up, press **F1** and choose a lower resolution, or set **Frame rate** to Original.
- If something looks or sounds wrong, press **F9**. It saves a problem report in the `reports` folder beside your saves. Reports contain game data: keep them private and describe the problem in words when you report it.

### Linux

The Linux version is experimental. Its launcher is one program with the same pages and settings as the Windows launcher, which also answers commands in a terminal. It needs an x64 PC with glibc 2.35 or newer, an X11 desktop (or Wayland with XWayland), a Vulkan graphics driver, about 2 GB free beyond your disc image, and these packages for building the game:

| Distribution | Install command |
| --- | --- |
| Ubuntu 24.04, Debian 13 | `sudo apt install clang cmake ninja-build python3 libsdl2-dev pkg-config curl unzip libvulkan1 mesa-vulkan-drivers` |
| Fedora | `sudo dnf install clang cmake ninja-build python3 SDL2-devel pkgconf curl unzip vulkan-loader mesa-vulkan-drivers` |
| Arch | `sudo pacman -S --needed clang cmake ninja python sdl2 pkgconf curl unzip vulkan-icd-loader` |

The compiler must be clang 17 or newer; Ubuntu 22.04 and Debian 12 need clang-18 and libc++-18-dev from apt.llvm.org. Then unpack **Galerians-Ash-Recomp-vX.Y.Z-Linux-x64.tar.gz** and open **galerians-ash-recomp** in the unpacked folder. Choose your disc image, then **Install** (the launcher goes to `~/.local/bin` and the applications menu, the game and saves to `~/.local/share/galerians-ash-recomp`) or **Keep it here** (a `Data` folder beside the launcher). In a terminal the same is:

```sh
./galerians-ash-recomp setup ~/Games/Galerians-Ash-USA.iso      # add --portable to keep it here
./galerians-ash-recomp play
```

Setup checks the disc as on Windows, lists any missing package with the command that installs it and builds the game. `./galerians-ash-recomp help` lists the other commands. The Linux program was tried only under WSL2 on Windows 11 (Ubuntu 24.04, with its software Vulkan driver): it updated an installation that 0.1.1's launcher script had set up, built the game again from the disc image that installation kept, kept the memory card and `keys.ini`, and the game ran its first 600 pictures. HDR is not available on Linux.

### Updating

The standalone launcher updates itself. It checks once a day, or when you click **Build & updates → Check for Updates…**, shows the release notes, and downloads and installs the new launcher after verifying it against the project's update key. If the new version changes the game itself, it rebuilds the game from the disc image your installation kept. Your memory card, quick saves and settings stay. Clear **Check for launcher updates automatically** to turn the daily check off.

The first start after an update from 0.1.1 or earlier tidies a Standard installation in the default folder: the built game and its tools move from `%LOCALAPPDATA%\Programs\Galerians Ash Recomp\Data` to `%LOCALAPPDATA%\Galerians Ash Recomp`, and a link is left in their place for the earlier launcher. Your saves do not move. The launcher says once where things went, and `logs\moved.log` lists each step.

## Saves and removal

| Mode | Player data folder | Built game, tools and logs |
| --- | --- | --- |
| Standard | `%APPDATA%\Galerians Ash Recomp\` | `%LOCALAPPDATA%\Galerians Ash Recomp\` (or `Data\` in a folder you chose) |
| Portable | `Data\` inside the chosen installation folder | the same |
| RecompLauncher | `recompdata\` in the library folder | the same |
| Linux | `~/.local/share/galerians-ash-recomp/`, or `Data/` beside a portable launcher | the same |

With the game and launcher closed, back up `Memory Cards\galerians.ps2`, `keys.ini` and `states`. To move a Portable installation, move the whole folder and reopen **Galerians Ash Recomp.exe**. To uninstall it, back up `Data` outside that folder first, then delete the folder. For Standard, delete the installation folder (`%LOCALAPPDATA%\Programs\Galerians Ash Recomp` unless you chose another), `%LOCALAPPDATA%\Galerians Ash Recomp` and the Start menu shortcut. Your account retains the player data.

## Graphics

Choose the settings in the launcher's **Graphics** page, or press **F1** during play to open the quick menu over the paused game. Both write the same lines of `keys.ini`.

- **Aspect ratio** Widescreen (16:9) shows more of each room at the sides instead of stretching the picture. Ultrawide fills the window or screen, up to 32:9; a new shape reaches the rooms at the next change of camera. Text and menus keep their shape in the middle of the screen, the status display (level, HP, AP and Nalcon, with the numbers R3 shows beside them) moves to the right edge, the markers around an enemy stay on it, and films and the boot screens stay 4:3. **F1** switches it during play.
- **Resolution** draws the game at 1 to 6 times the console's own resolution. The game draws 224 lines a picture, half of an interlaced TV picture, so 2× has all 448 lines the console shows, 4× suits a 720p screen, 5× a 1080p screen and 6× a 1440p screen or larger. The launcher picks the one that fits your screen when it first sets up the game.
- **Motion blur** On, as on the console, the game blends each picture of its 3D scenes with the one before, which leaves a faint trail behind whatever moves. Off keeps motion sharp. **F1** switches it during play.
- **Frame rate** shows pictures made between the game's own 60 a second, for 120, 180 or 240 pictures a second on a screen that refreshes that fast. The game itself runs at its original speed. Original turns this off. Pictures are made where the 3D moves: in the rooms, the game's own 3D scenes and while you turn the camera. Films, menus and still screens have nothing that moves in 3D: there the pictures between the game's own show the same picture again, so they look as at 60 although the FPS counter counts them.
- **Picture look** chooses how the picture is enlarged to the window: sharp, crisp or soft, each with or without smoothed edges. **F2** steps through the looks during play.
- **Text and menus** sets how sharply the 2D parts are drawn above 1×.
- **VSync**, **FPS counter**, **HDR** and **Window mode** work as in the other recomps of this family; **F11** or **Alt+Enter** switches fullscreen during play.

The picture holds still: on the console every other picture is drawn half a line lower, which makes edges shimmer, and the build removes that shift with PCSX2's no-interlacing patch for this disc.

## Controls

A controller works as soon as it is plugged in; its buttons are those of the PlayStation pad in the same places.

**Button prompts** chooses the button icons of the Option screen's controls: **PlayStation** (Cross, Circle, Square, Triangle), **Xbox** (A, B, X, Y), **Nintendo Switch** (B, A, Y, X, in the same places as the Xbox letters' buttons) or **The game's own**. **Automatic**, the default, follows the controller in port 1 and keeps the game's own icons with a keyboard. The icons are drawn sharply at the game's resolution from Kenney's Input Prompts (CC0). Set it in the launcher's **Controls** page or the quick menu. The picture of the controller on that screen stays a PlayStation 2 pad, and the arrows of the left-handed layout (E) stay as the game draws them.

The keyboard and mouse stand for the pad's buttons as follows.

| PlayStation button | Default keys |
| --- | --- |
| D-pad | Arrow keys |
| Left stick | W, A, S, D |
| Right stick | I, J, K, L |
| Cross | Space, Enter |
| Circle | E, middle mouse button |
| Square | Left mouse button |
| Triangle | Right mouse button |
| L1 / R1 | Left Shift / F |
| L2 / R2 | Q / R |
| Start | Esc |
| Select | Tab, Backspace |

Press **F1** and choose **Keys** to see or change them during play, or use **Controls → Edit keys…** in the launcher to open `keys.ini`. The function keys belong to the program: **F1** quick menu, **F2** picture look, **F5** quick save, **F8** quick load, **F9** problem report, **F11** or **Alt+Enter** fullscreen. On a controller, hold Select and press Start for the quick menu. The game shows its own PlayStation button icons.

### Free camera (experimental)

With **Free camera** on, the right stick turns the camera while you have control. It is off until you turn it on in the launcher's **Controls** page or the quick menu (**F1**). Off, the right stick does what it does in the original game: a first-person look from Rion's eyes.

- **Right stick** left and right turns the camera around what it looks at; up and down lowers or raises it (up looks up). The camera stays above the floor.
- **R3** (click the right stick) puts the game's own camera back. At the game's own camera, R3 does what it always did: it shows more or fewer numbers in the status display.
- Moving follows the turned camera: up on the left stick or the d-pad walks away from where you are looking.

The turn is kept when the game cuts to another camera, until you put it back. The game's own scenes keep their camera, and the turn comes back when you have control again; films and menus are unchanged. On the keyboard, I, J, K and L are the right stick and C is R3. If you use the game's key setting that swaps the sticks, the camera turns with the left stick instead.

The free camera is experimental. The rooms were made to be seen from the game's angles, so a turned camera can end up inside walls and scenery or look past the edge of a room, and it has been tried in the first rooms only. If it gets in your way, turn it off.

## Known limitations

This is a first preview. Testing so far covered building from the disc, automated, muted runs from the opening film to the first room, and about fifteen minutes played by hand in a window with a controller (the first rooms, fights, picking up items and the Serum menu), on one Windows 11 PC with an Nvidia card. Sound, memory card saves, a complete playthrough, AMD and Intel graphics cards, Windows 10 and Linux remain open. A vector program that setup does not know compiles the first time the game uses it, which can stutter once. The widened view and the status display at its edge were checked over replays of those sessions; ultrawide (checked from 21:9 to 32:9) in the first rooms only. Button prompts were checked on the Option screen; an icon the game shows elsewhere keeps its original look until it is added to `scripts/galerians-buttons.txt`. The [free camera](#free-camera-experimental) is experimental: a turned camera can end up inside walls and scenery. The launcher is unsigned, so Windows SmartScreen may ask before opening it.

## Building from source

From a tagged source archive or a clean checkout, run the following in the folder containing `release/` with Python 3.11 or newer on Windows.

```powershell
python release/package.py --fetch-windows-tools
```

The packager verifies the pinned compiler download and writes the launcher, the RecompLauncher ZIP, the Linux archive and `SHA256SUMS` under `dist/`. The launcher itself, its installer, the Linux launcher and the release tools are the shared launcher in `src/recomp-launcher` (the version `src/recomp-launcher.txt` names), with this game's names, settings and artwork from `release/game.json`. `python3 release/package.py --linux-only` writes just the Linux archive. `python release/check_release.py dist/<release folder>` checks a release before it is uploaded. `python release/update_tools.py sign dist/<release folder>` signs a release with the maintainer's private key and writes the `appcast.xml` that is uploaded with it. The private key never leaves the maintainer's PC.


## Contributing

Report the launcher version, install mode, Windows version, GPU and driver, the place in the game, and steps to reproduce the issue. Keep disc images, generated game code, problem reports, saves and captures private. Remove personal paths from log excerpts.

Submit original or appropriately licensed source with its notices and use synthetic test fixtures. Update the corresponding SHA-256 entries in `release/public-files.sha256` in the same commit; `python release/package.py --write-manifest` writes them from a reviewed working tree.

```powershell
python -m unittest discover -s tests -p "test_*.py"
python release/package.py --check
```

## License

Copyright © 2026 Galerians: Ash Recomp contributors. The project’s original code and documentation are licensed under the GNU General Public License, version 3 only (`GPL-3.0-only`). Third-party components retain their own licenses. [Project license](LICENSE) · [Upstream authors and component licenses](THIRD_PARTY.md)

The game and its trademarks belong to their respective owners. This is an independent project unaffiliated with Enterbrain, Polygon Magic or Sony Interactive Entertainment.
