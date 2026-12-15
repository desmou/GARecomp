# Galerians Ash Recomp v0.1.1

Play the USA PlayStation 2 edition of *Galerians: Ash* on Windows x64, and try it on Linux x64 (experimental). The launcher builds a native game on your PC from your own disc.

> **USA PlayStation 2 disc required.** Use an `.iso` image of your own disc (`SLUS-20560`).

### Fixed in this release

- **Setup on exFAT and FAT32 drives.** With the game folder on a drive formatted exFAT or FAT32 (common on external and secondary drives), Windows setup stopped at "The build tools could not be fetched" while unpacking Ninja. Windows' own unpacker gives these files a 1970 date, which those drives cannot store. Setup now unpacks them another way when that happens, and it builds the game on such drives.
- **A clearer message.** When the build tools cannot be set up, the message no longer blames the internet connection for every failure: the lines above it say what went wrong.

Nothing changes in the game itself, but the launcher builds the game again once from the disc image your installation kept: accept the update when it is offered, or click **Build & updates → Check for Updates…**. If setup failed for you before, simply run it again.

### Download

- **Windows x64.** Open the standalone EXE, click **Choose ISO…**, choose Standard or Portable and select a writable folder. First setup needs internet and about 2 GB beyond your image. [Windows launcher](https://github.com/desmou/GARecomp/releases/download/v0.1.1/Galerians-Ash-Recomp-Windows-x64.exe)
- **RecompLauncher.** Extract the ZIP to a library folder, keeping the EXE and `recomplauncher.json` together, then choose **Add a build**. [Windows x64 ZIP](https://github.com/desmou/GARecomp/releases/download/v0.1.1/Galerians-Ash-Recomp-v0.1.1-Windows-x64.zip)
- **Linux x64 (experimental).** Unpack the archive and run `./galerians-ash-recomp setup` followed by the path of your image. [Linux archive](https://github.com/desmou/GARecomp/releases/download/v0.1.1/Galerians-Ash-Recomp-v0.1.1-Linux-x64.tar.gz)
- **Source archives.** GitHub supplies the source for this tag. [Tagged source](https://github.com/desmou/GARecomp/tree/v0.1.1)

### Known limitations

Tested so far: automated, muted runs from the opening to the first room, and about fifteen minutes played by hand with a controller through the first rooms. Sound, memory card saves, a complete playthrough, AMD and Intel graphics cards and Windows 10 remain open. The free camera is experimental: a turned camera can end up inside walls and scenery. [Player guide](https://github.com/desmou/GARecomp/blob/v0.1.1/README.md#known-limitations) · [Component notices](https://github.com/desmou/GARecomp/blob/v0.1.1/THIRD_PARTY.md)
