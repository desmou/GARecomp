# Galerians Ash Recomp v0.1.0 — First Windows Preview

Play the USA PlayStation 2 edition of *Galerians: Ash* on Windows x64. The launcher builds a native game on your PC from your own disc.

> **USA PlayStation 2 disc required.** Use an `.iso` image of your own disc (`SLUS-20560`).

### In this first release

- The game is translated to native code and drawn through Direct3D 12 at 1 to 6 times the console's resolution, up to 4K and beyond.
- The code the game loads from `DATA/OVER0.BD2` after it starts is translated too, from your own disc, and the vector programs that draw its 3D are taken from the disc's boot program, so setup builds the game without playing it first.
- **Widescreen** shows more of each room at the sides, and **Ultrawide** fills the window up to 32:9; text and menus keep their shape, the status display and the numbers R3 shows beside it move to the right edge, the markers around an enemy stay on it, and films and the boot screens stay 4:3.
- A steady picture: the half-line shift between pictures is gone, and 2× and above show all 448 lines of the console's picture.
- **Motion blur** can be turned off for sharp motion in the 3D scenes; on, as on the console, by default.
- **Button prompts** shows the Option screen's buttons as PlayStation, Xbox or Nintendo Switch buttons, following your controller.
- **Frame rate** shows pictures made between the game's own 60 a second, for 120, 180 or 240 frames per second, in the rooms and the game's 3D scenes. The game runs at its original speed.
- **Free camera (experimental)**: the right stick turns the camera around what it looks at and raises or lowers it, above the floor, while you have control (the game's own scenes keep their camera); moving follows the turned camera, and R3 puts the game's camera back. It is off until you turn it on in the launcher's Controls page or the quick menu; off, the right stick keeps the game's first-person look.
- Six picture looks, HDR, quick saves on **F5** and **F8**, and a quick menu on **F1** for the settings and keys.
- Keyboard, mouse and controller input, with every binding in `keys.ini`.
- The launcher updates itself: it checks once a day, and accepts only releases signed with the project's key.

### Download

- **Windows x64.** Open the standalone EXE, click **Choose ISO…**, choose Standard or Portable and select a writable folder. First setup needs internet and about 2 GB beyond your image. [Windows launcher](https://github.com/desmou/GARecomp/releases/download/v0.1.0/Galerians-Ash-Recomp-Windows-x64.exe)
- **RecompLauncher.** Extract the ZIP to a library folder, keeping the EXE and `recomplauncher.json` together, then choose **Add a build**. [Windows x64 ZIP](https://github.com/desmou/GARecomp/releases/download/v0.1.0/Galerians-Ash-Recomp-v0.1.0-Windows-x64.zip)
- **Linux (experimental).** [Linux x64 archive](https://github.com/desmou/GARecomp/releases/download/v0.1.0/Galerians-Ash-Recomp-v0.1.0-Linux-x64.tar.gz)
- **Source archives.** GitHub supplies the source for this tag. [Tagged source](https://github.com/desmou/GARecomp/tree/v0.1.0)

### Known limitations

Tested so far: automated, muted runs from the opening to the first room, and about fifteen minutes played by hand with a controller through the first rooms, fights, picking up items and the Serum menu. Sound, memory card saves, a complete playthrough, AMD and Intel graphics cards and Windows 10 remain open. Widescreen and its status display have been checked over those sessions, ultrawide in the first rooms only, and button prompts on the Option screen. The free camera is experimental: a turned camera can end up inside walls and scenery. [Player guide](https://github.com/desmou/GARecomp/blob/v0.1.0/README.md#known-limitations) · [Component notices](https://github.com/desmou/GARecomp/blob/v0.1.0/THIRD_PARTY.md)
