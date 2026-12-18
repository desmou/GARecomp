"""The game's own parts of the public source: its build inputs and patches, its settings and its RecompLauncher entry,
with synthetic files only. What every game shares is checked by tests/test_shared_launcher.py."""
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "release"))
import package
import recomp_profile

WORKER = ROOT / "scripts/prepare_windows.ps1"


def constant(script, name):
    return re.search(rf"^\${name} = '?([^'\r\n]+)'?$", script, re.M)[1]


def values(name):
    """The values of a setting's choices, in the launchers' order (the settings table)."""
    (setting,) = [s for s in recomp_profile.settings() if s["name"] == name]
    return [c["value"] for c in setting["choices"]]


class AllowList(unittest.TestCase):
    def test_takes_the_build_sources(self):
        for name in ("CMakeLists.txt", "LICENSE", "scripts/port.sh", "scripts/portable.ps1", "runtime/src/system.cpp",
                     "runtime/src/gs/gpu/framegen.inc", "host/ps2run.rc", "cmake/toolchain.cmake", "tests/test_main.cpp"):
            self.assertTrue(package.allowed(name), name)

    def test_refuses_game_data_and_built_files(self):
        for name in ("games/galerians/disc.iso", "games/galerians/entries.txt", "generated/galerians/unit_000.cpp",
                     "build/native-galerians/ps2run.exe", "third_party/sdl2/SDL2.dll", "runtime/src/dump.bin",
                     "scripts/tool.exe", "host/shot.png", "../LICENSE", "/etc/passwd", ".git/config",
                     "runtime/.cache/x.cpp", "README.md", "docs/disc-boot.md", "assets/icon.ico", "scripts/SLUS_205.60",
                     "runtime/games/x.cpp", "tests/data/card.ps2", "host/movie.pss"):
            self.assertFalse(package.allowed(name), name)


class EmbeddedSource(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = package.approved_source(ROOT)
        cls.build, cls.version = package.release_version(cls.source)
        cls.icon = package.launcher_art(None)[0][0]
        cls.payload, cls.revision = package.support_payload(cls.source, cls.version, cls.icon)

    def test_entry_points_are_addresses_or_overlay_offsets(self):
        lines = (ROOT / "scripts/galerians-entries.txt").read_text(encoding="ascii").split()
        self.assertTrue(lines)
        self.assertEqual(lines, sorted(set(lines)))
        for line in lines:
            self.assertRegex(line, r"^([0-9a-f]{6}|002E7000_E61845B4:[0-9a-f]+)$")

    def test_widescreen_toggle_is_the_projection_factor(self):
        # The addresses and the game's own instructions there (mtc1 at, $f22: the projection factor; mtc1 at, $f1: the screen width the
        # game culls by): the factor they are scaled by comes from the runtime.
        lines = [line.split("#")[0].split() for line in (ROOT / "scripts/galerians-widescreen.txt").read_text(encoding="ascii").splitlines()]
        self.assertEqual([fields for fields in lines if fields], [["001E0104", "4481B000", "widescreen_scale"], ["001E0180", "44810800", "widescreen_widen"]])
        # the translator scales an mtc1 or lwc1 by the picture shape (or divides by it), and the runtime gives the factor out and shows
        # that shape
        translator = (ROOT / package.VENDORED / "recomp/main.cpp").read_text(encoding="utf-8")
        for condition in ('condition == "widescreen_scale"', 'condition == "widescreen_widen"'):
            self.assertIn(condition, translator)
        self.assertIn('"widescreen_scale" : "widescreen_widen"', (ROOT / package.VENDORED / "recomp/codegen.cpp").read_text(encoding="utf-8"))
        system = (ROOT / package.VENDORED / "runtime/src/system.cpp").read_text(encoding="utf-8")
        for name in ("std::uint32_t widescreen_scale(std::uint32_t bits)", "std::uint32_t widescreen_widen(std::uint32_t bits)",
                     "constexpr float kWidest = 32.0f / 9.0f;"):
            self.assertIn(name, system)
        abi = (ROOT / package.VENDORED / "runtime/include/ps2/ee_live_abi.hpp").read_text(encoding="utf-8")
        for name in ("X(std::uint32_t, widescreen_scale", "X(std::uint32_t, widescreen_widen"):
            self.assertIn(name, abi)
        self.assertIn('--toggles "$here/galerians-widescreen.txt"', (ROOT / "scripts/build_game.sh").read_text(encoding="utf-8"))

    def test_free_camera_hooks_the_view_build(self):
        # The right stick moves the eye (s2) around the target (s3) just before 0x1E4390 calls 0x1E0228, no lower than 1250 under it, and
        # the eye is put back after the copies to 0x29F240 (the game's own instructions there are kept). The game tells the free camera
        # its mode (5 and B: play), hides its own look test and R3 from itself while the free camera has them, turns its move yaw (two
        # ways of moving, stick and d-pad) and says when the sticks are swapped.
        lines = [line.split("#")[0].split() for line in (ROOT / "scripts/galerians-camera.txt").read_text(encoding="ascii").splitlines()]
        self.assertEqual([fields for fields in lines if fields], [
            ["001E43B8", "C62C0054", "look_at", "s2", "s3", "1250"],
            ["001E43F0", "C6200054", "look_at_end"],
            ["00113470", "8E232E60", "look_play", "v1", "5", "B"],
            ["00115A8C", "DFBF0000", "look_hide", "v0"],
            ["001E5150", "00621827", "look_key", "v1", "400"],
            ["00116A14", "C78130AC", "look_yaw", "f1"],
            ["00116AF4", "C78130AC", "look_yaw", "f1"],
            ["00117420", "C78130AC", "look_yaw", "f1"],
            ["00117578", "C78130AC", "look_yaw", "f1"],
            ["00115A64", "8F82304C", "look_stick", "v0"],
        ])
        self.assertIn('--toggles "$here/galerians-camera.txt"', (ROOT / "scripts/build_game.sh").read_text(encoding="utf-8"))
        translator = (ROOT / package.VENDORED / "recomp/main.cpp").read_text(encoding="utf-8")
        for condition in ('condition == "look_at"', 'condition == "look_at_end"', 'condition == "look_play"', 'condition == "look_hide"',
                          'condition == "look_key"', 'condition == "look_yaw"', 'condition == "look_stick"'):
            self.assertIn(condition, translator)
        system = (ROOT / package.VENDORED / "runtime/src/system.cpp").read_text(encoding="utf-8")
        for name in ("void look_at(std::uint32_t eye, std::uint32_t target, std::uint32_t below)", "void look_at_end()", "void look_play(bool play)",
                     "bool look_hide()", "bool look_key()", "std::uint32_t look_yaw(std::uint32_t bits)", "void look_stick(bool left)"):
            self.assertIn(name, system)
        abi = (ROOT / package.VENDORED / "runtime/include/ps2/ee_live_abi.hpp").read_text(encoding="utf-8")
        for name in ("X(void, look_at,", "X(void, look_at_end,", "X(void, look_play,", "X(bool, look_hide,", "X(bool, look_key,",
                     "X(std::uint32_t, look_yaw,", "X(void, look_stick,"):
            self.assertIn(name, abi)

    def test_free_camera_is_a_setting(self):
        # free_camera in keys.ini, the quick menu and the launcher; off leaves the game's camera alone.
        system = (ROOT / package.VENDORED / "runtime/src/system.cpp").read_text(encoding="utf-8")
        self.assertIn("if (!g_options.free_camera.load(std::memory_order_relaxed))", system)
        keymap = (ROOT / package.VENDORED / "host/keymap.cpp").read_text(encoding="utf-8")
        self.assertIn('name == "freecamera"', keymap)
        self.assertIn('"freecamera", std::string("free_camera = ")', keymap)
        for name in ("host/quickmenu.cpp", "host/window.cpp"):
            self.assertIn("case Command::free_camera:", (ROOT / package.VENDORED / name).read_text(encoding="utf-8"))
        # The launchers have it as one of the game's own settings (release/game.json), on the Controls page after the launcher's own.
        (camera,) = [s for s in recomp_profile.settings() if s["name"] == "free_camera"]
        self.assertEqual((camera["label"], camera["page"], camera["store"], camera["default"]),
                         ("Free camera (experimental)", "controls", "keys", "off"))
        self.assertEqual(values("free_camera"), ["off", "on"])
        controls = sorted((s["slot"], s["name"]) for s in recomp_profile.settings() if s["page"] == "controls")
        self.assertEqual(controls[-1][1], "free_camera")
        # It is experimental, and says so wherever it can be switched and in the player's guide and release notes.
        quickmenu = (ROOT / package.VENDORED / "host/quickmenu.cpp").read_text(encoding="utf-8")
        self.assertIn('"Free camera (experimental):  < "', quickmenu)
        setting = next(s for s in json.loads((ROOT / "recomplauncher.json").read_text(encoding="utf-8"))["settings"] if s["id"] == "free_camera")
        self.assertEqual(setting["label"], "Free camera (experimental)")
        self.assertIn("### Free camera (experimental)", (ROOT / "README.md").read_text(encoding="utf-8"))
        self.assertIn("**Free camera (experimental)**", (ROOT / "release/notes-0.1.0.md").read_text(encoding="utf-8"))
        # Being experimental, it is off until the player turns it on: in the runtime, the window's keys.ini, and the launcher.
        options = (ROOT / package.VENDORED / "runtime/include/ps2/system.hpp").read_text(encoding="utf-8")
        self.assertIn("std::atomic<bool> free_camera{false};", options)
        window = (ROOT / package.VENDORED / "host/window.cpp").read_text(encoding="utf-8")
        self.assertIn("!ps2::g_options.free_camera_off && g_keys.free_camera == 1) ps2::g_options.free_camera = true;", window)
        (camera,) = [o for o in package.GAME["options"] if o["name"] == "free_camera"]
        self.assertEqual((camera["page"], camera["default"]), ("Controls", "off"))

    def test_replays_give_the_free_camera_the_recorded_stick(self):
        # A recording holds the pad only where it changed. The game keeps what it was last given, and the free camera reads the frame's
        # own pad state: a replay gives it the recording's in every frame, or a run that turned the camera does not replay.
        quick = (ROOT / package.VENDORED / "runtime/src/quick_keys.inc").read_text(encoding="utf-8")
        self.assertIn("if (g_rep.have[p]) pads[p] = g_rep.held[p];", quick)

    def test_picture_instructions(self):
        # Both fields drawn at one height (always), and the motion blur strength read as 0 while the player has it off.
        lines = [line.split("#")[0].split() for line in (ROOT / "scripts/galerians-picture.txt").read_text(encoding="ascii").splitlines()]
        self.assertEqual([fields for fields in lines if fields], [["001F0D5C", "30420000", "always"], ["001F112C", "00000000", "always"],
                                                                  ["00100148", "24030000", "motion_blur_off"]])
        self.assertIn('--toggles "$here/galerians-picture.txt"', (ROOT / "scripts/build_game.sh").read_text(encoding="utf-8"))
        translator = (ROOT / package.VENDORED / "recomp/main.cpp").read_text(encoding="utf-8")
        for condition in ('condition == "always"', 'condition == "motion_blur_off"'):
            self.assertIn(condition, translator)
        keymap = (ROOT / package.VENDORED / "host/keymap.cpp").read_text(encoding="utf-8")
        self.assertIn('name == "motionblur"', keymap)
        (blur,) = [s for s in recomp_profile.settings() if s["name"] == "motion_blur"]
        self.assertEqual((blur["label"], blur["page"], blur["store"], blur["default"]), ("Motion blur", "display", "keys", "on"))
        self.assertEqual(values("motion_blur"), ["on", "off"])

    def test_large_texture_coordinates_are_numbers(self):
        # The game's last draw of a 3D frame and its film subtitles use S, T and Q with an exponent of 255 (no NaN on the GS).
        gs = (ROOT / package.VENDORED / "runtime/src/gs/gs.cpp").read_text(encoding="utf-8")
        self.assertEqual(gs.count("set_stq(v, sbits, tbits, qbits);"), 2)
        self.assertNotIn("std::memcpy(&v.s, &sbits, 4);\n    std::memcpy(&v.t, &tbits, 4);\n    v.u", gs)

    def test_boot_screens_stay_4_3(self):
        # The boot screens draw 12 to 14 shapes in perspective, the title 90 and more: hud.txt's min_3d sits between.
        lines = [line.split("#")[0].split() for line in (ROOT / "scripts/galerians-hud.txt").read_text(encoding="ascii").splitlines()]
        self.assertEqual([fields for fields in lines if fields][0], ["min_3d", "50"])
        self.assertIn('"$here/galerians-hud.txt" > "$game/hud.txt"', (ROOT / "scripts/build_game.sh").read_text(encoding="utf-8"))
        gs = (ROOT / package.VENDORED / "runtime/src/gs/gs.cpp").read_text(encoding="utf-8")
        self.assertIn('" min_3d %u"', gs)
        self.assertIn("g_3d >= hud::g_min_3d", gs)

    def test_button_icons_reach_the_game_folder(self):
        art = (ROOT / package.VENDORED / "runtime/src/gs/gpu/button_art.inc").read_text(encoding="utf-8")
        drawn = {(int(style), name) for style, name in re.findall(r'\{([0-9]), "([a-z_0-9]+)"', art)}
        icons = [line.split("#")[0].split() for line in (ROOT / "scripts/galerians-buttons.txt").read_text(encoding="ascii").splitlines()]
        icons = [fields for fields in icons if fields]
        self.assertTrue(icons)
        for word, hash_, buttons in icons:
            self.assertEqual(word, "icon")
            self.assertRegex(hash_, r"^[0-9a-f]{16}$")
            self.assertLessEqual(len(buttons.split("/")), 2)  # one button, or two one above the other
            for button in buttons.split("/"):
                for style in (2, 3, 4):  # PlayStation, Xbox and Nintendo Switch each have a picture of the button
                    self.assertIn((style, button), drawn)
        self.assertEqual(len({fields[1] for fields in icons}), len(icons))
        self.assertIn('"$here/galerians-buttons.txt" > "$game/buttons.txt"', (ROOT / "scripts/build_game.sh").read_text(encoding="utf-8"))
        self.assertIn("upper.find('/')", (ROOT / package.VENDORED / "runtime/src/gs/gpu/buttons.inc").read_text(encoding="utf-8"))
        self.assertIn("Creative Commons Zero", art)

    def test_status_display_goes_to_the_right_edge(self):
        # Its sprites' three pages, held to the rows it lies in; the numbers R3 shows beside the bars, from a font page's lower rows,
        # drawn after the bars (follows: before them the same digits are damage numbers); the labels the game puts in the scene before
        # the status display (damage numbers and picked-up items from that font page, item and room names below it), which must not
        # make a frame a menu's; its untextured bar fills with them (hud_fills); and the markers around the enemy it faces, 2D at the
        # enemy's depth placed with the widened projection, kept where the game puts them (depth_tested_is_3d_below). Each label or
        # marker drawn first made its frame a menu's and put the status display back in the middle while it showed.
        lines = [line.split("#")[0].split() for line in (ROOT / "scripts/galerians-hud.txt").read_text(encoding="ascii").splitlines()]
        self.assertEqual([fields for fields in lines if fields][1:], [["hud_page", "3D40", "tbw", "2", "rows", "8", "72"],
                                                                     ["hud_page", "3D80", "tbw", "2", "rows", "8", "72"],
                                                                     ["hud_page", "3DC0", "tbw", "4", "rows", "8", "72"],
                                                                     ["hud_page", "3E00", "tbw", "2", "rows", "40", "72", "texels", "96", "127",
                                                                      "follows"],
                                                                     ["label_page", "3E00", "tbw", "2"], ["labels_outside_hud_rows"],
                                                                     ["hud_fills"], ["depth_tested_is_3d_below", "FF0000"]])
        gs = (ROOT / package.VENDORED / "runtime/src/gs/gs.cpp").read_text(encoding="utf-8")
        self.assertIn('std::string(flag) == "hud_fills"', gs)
        self.assertIn("hud::holds(", gs)
        self.assertIn('" depth_tested_is_3d_below %x"', gs)
        self.assertIn("world = s.queue[i].z < hud::g_depth_world_below;", gs)
        self.assertIn('else if (key == "texels" && is_number(i + 2)) r.vtop = num(i + 1), r.vbottom = num(i + 2)', gs)  # rows of the texture
        self.assertIn('else if (key == "follows" && word == "hud_page") r.follows = true, ++i;', gs)
        self.assertIn("(!r.follows || g_frame == 1))\n            return true;", gs)
        self.assertIn('std::string(flag) == "labels_outside_hud_rows"', gs)
        self.assertIn("if (hud::g_frame < 0 && !label) {", gs)
        # Frame generation records a 2D shape where the widescreen picture draws it, not where the game put it.
        self.assertIn("if (q != s.queue) fg::placed(q, needed);", gs)

    def test_overlay_image_is_named_as_the_translator_names_it(self):
        # galerians_overlay.py writes games/galerians/overlays/<base>_<crc>.bin; the entry tokens use that name.
        overlay = (ROOT / "scripts/galerians_overlay.py").read_text(encoding="utf-8")
        self.assertIn("BASE = 0x002E7000", overlay)
        self.assertIn('"%08X_%08X.bin"', overlay)
        build = (ROOT / "scripts/build_game.sh").read_text(encoding="utf-8")
        self.assertIn("galerians_overlay.py", build)
        port = (ROOT / package.VENDORED / "scripts/port.sh").read_text(encoding="utf-8")
        self.assertIn('overlays=(--overlays "$game/overlays")', port)

    def test_vector_programs_come_from_the_boot_program(self):
        # Setup builds the VU1 programs from SLUS_205.60 (positions and digests in galerians-vu-layouts.txt) and runs no test run.
        build = (ROOT / "scripts/build_game.sh").read_text(encoding="utf-8")
        self.assertIn('"$py" -I "$here/galerians_vectors.py" "$image" "$game"', build)
        self.assertIn("explore=0\n", build)
        self.assertIn("--explore) explore=1 ;;", build)
        self.assertLess(build.index("galerians_vectors.py"), build.index("bash scripts/port.sh"))
        vectors = (ROOT / "scripts/galerians_vectors.py").read_text(encoding="utf-8")
        self.assertIn('SHA256 = "4d243120a86925587afd4ab4234d05a0df687bcf7fe647cc9bf69f78051dcec1"', vectors)
        layouts = [line.split() for line in (ROOT / "scripts/galerians-vu-layouts.txt").read_text(encoding="ascii").splitlines()
                   if line.strip() and not line.startswith("#")]
        self.assertEqual([fields[0] for fields in layouts], ["vu1", "entries"] * 3 + ["vu0", "entries"])
        names = [name for fields in layouts if fields[0] == "entries" for name in fields[1:]]
        self.assertEqual(len(names), 41)
        self.assertEqual(len(set(names)), 41)
        for fields in layouts:
            if fields[0] in ("vu0", "vu1"):
                self.assertRegex(fields[1], r"^[0-9a-f]{64}$")
                for span in fields[2:]:
                    target, offset, size = (int(part, 16) for part in span.split(":"))
                    self.assertLessEqual(target + size, 4096 if fields[0] == "vu0" else 16384)
                    self.assertLessEqual(offset + size, 1943032)
            else:
                for name in fields[1:]:
                    self.assertRegex(name, r"^[0-9A-F]{16}_[0-9A-F]{4}$")

    def test_vector_programs_are_checked(self):
        # A synthetic boot program and layout: the image is built from its ranges, and a wrong digest or range stops it.
        spec = importlib.util.spec_from_file_location("galerians_vectors", ROOT / "scripts/galerians_vectors.py")
        vectors = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(vectors)
        elf = bytes(range(256)) * 8
        image = bytearray(16384)
        image[0x10:0x30] = elf[0x100:0x120]
        image[0x800:0x808] = elf[0x8:0x10]
        digest = hashlib.sha256(image).hexdigest()
        text = f"# test\nvu1 {digest} 10:100:20 800:8:8\nentries 0123456789ABCDEF_0010 FEDCBA9876543210_0800\n"
        programs = vectors.images(elf, text)
        self.assertEqual(sorted(programs), [("vu1", "0123456789ABCDEF_0010"), ("vu1", "FEDCBA9876543210_0800")])
        self.assertEqual(programs[("vu1", "0123456789ABCDEF_0010")], bytes(image))
        for bad in (text.replace("10:100:20", "10:101:20"), text.replace("800:8:8", "3ffc:8:8"),
                    text.replace("_0010", "_0011"), text.replace("entries", "#")):
            with self.assertRaises(ValueError):
                vectors.images(elf, bad)

class Manifest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.profile = json.loads((ROOT / "recomplauncher.json").read_text(encoding="utf-8"))
        cls.worker = WORKER.read_text(encoding="utf-8")

    def test_disc_matches_the_worker(self):
        (game,) = self.profile["inputs"]
        self.assertEqual(game["id"], "game")
        self.assertEqual(game["check"], {"ids": [constant(self.worker, "Serial")], "iso9660": constant(self.worker, "BootName")})
        self.assertEqual(game["dumps"], [{"name": "USA", "size": int(constant(self.worker, "DiscSize")), "crc32": "5524c811"}])
        self.assertEqual(game["formats"], [{"type": "file", "extensions": ["iso"]}])
        self.assertEqual(constant(self.worker, "Serial"), package.SERIAL)

    def test_saves_and_settings(self):
        self.assertEqual(self.profile["saves"], ["{data}/Memory Cards/galerians.ps2", "{data}/keys.ini"])
        self.assertEqual(package.GAME["memory_card"], "galerians.ps2")
        # RecompLauncher offers every setting the launchers have.
        self.assertEqual([s["id"] for s in self.profile["settings"]],
                         ["window", "aspect", "scale", "fps", "vsync", "motion_blur", "look", "sharp_2d", "fps_counter", "hdr",
                          "hdr_paper_white", "hdr_peak", "button_prompts", "stick_deadzone", "free_camera"])
        self.assertEqual({s["id"] for s in self.profile["settings"]}, {s["name"] for s in recomp_profile.settings()})

    def test_setting_words_are_the_games(self):
        keymap = (ROOT / package.VENDORED / "host/keymap.cpp").read_text(encoding="utf-8")
        self.assertEqual(sorted(values("look")),
                         sorted(re.findall(r'"([a-z_]+)"', re.search(r"words\[kLookCount\] = \{([^}]+)\}", keymap)[1])))
        self.assertEqual(values("sharp_2d"),
                         re.findall(r'"([a-z_]+)"', re.search(r"kWords\[\] = \{([^}]+)\}", keymap)[1]))
        # the button prompts words, in the order of the game's setting (0 automatic ... 4 Nintendo Switch)
        self.assertEqual(values("button_prompts"),
                         re.findall(r'"([a-z_]+)"', re.search(r"button_prompts_word\(int prompts\) \{[^{]*\{([^}]+)\}", keymap)[1]))
        # The template the launcher starts keys.ini from only has names the game reads.
        for line in (ROOT / "scripts/keys.ini").read_text(encoding="utf-8").splitlines():
            if line and line[0] != "#":
                name = line.split("=")[0].strip()
                squashed = name.replace("_", "")
                self.assertTrue(f'{{"{name}"' in keymap or f'name == "{squashed}"' in keymap, name)


class LauncherSources(unittest.TestCase):
    def test_names(self):
        files = {"game.h": recomp_profile.header().decode(), "game_linux.h": recomp_profile.linux_header().decode(),
                 "game_settings.h": recomp_profile.settings_header().decode(),
                 "game_commands.h": recomp_profile.commands_header().decode(), WORKER.name: WORKER.read_text(encoding="utf-8")}
        for name, source in files.items():
            for other in ("Command Mission", "MMXCM", "mmxcm", "GXRP08", "CommandMission", "dolphin", "Dolphin"):
                self.assertNotIn(other, source, f"{name}: {other}")
        self.assertIn("scripts/prepare_windows.ps1", package.SCRIPTS)
        self.assertIn("scripts/prepare_linux.sh", package.LINUX_SCRIPTS)

    def test_profile_is_this_games(self):
        profile = package.GAME
        self.assertEqual((profile["app"], profile["serial"], profile["files"], profile["id"]),
                         ("Galerians Ash Recomp", "SLUS-20560", "Galerians-Ash-Recomp", "galerians-ash-recomp"))
        self.assertEqual((profile["game_dir"], profile["build_dir"]), ("games/galerians", "build/native-galerians"))
        # Its updates come from this game's releases.
        self.assertEqual(profile["repository"], "desmou/GARecomp")
        # One picture is half of an interlaced TV picture: 224 lines.
        self.assertEqual(profile["picture"]["lines"], 224)
        self.assertEqual([o["name"] for o in profile["options"]], ["motion_blur", "free_camera"])

    def test_default_keys_describe_the_newer_settings(self):
        text = (ROOT / "scripts/keys.ini").read_text(encoding="utf-8")
        lines = {line.split("=")[0].strip().lstrip("# ") for line in text.splitlines() if "=" in line}
        for name in ("vsync", "show_fps", "stick_deadzone", "widescreen"):
            self.assertIn(name, lines)
        self.assertIn("\nstick_deadzone = 0\n", text)
        # The first start writes scale and fps over the commented lines of the game's own keys.ini.
        self.assertIn("# scale = 1", text.splitlines())
        self.assertIn("# fps = off", text.splitlines())

    def test_version(self):
        build, version = package.release_version({"release/version.txt": (ROOT / "release/version.txt").read_bytes()})
        self.assertGreaterEqual(build, 1)
        self.assertTrue((ROOT / f"release/notes-{version}.md").is_file())
        self.assertIn(f"v{version}", (ROOT / "README.md").read_text(encoding="utf-8"))
        notices = (ROOT / "THIRD_PARTY.md").read_text(encoding="utf-8")
        self.assertIn(package.LLVM_MINGW[0].split("/")[-2], notices)


if __name__ == "__main__":
    unittest.main()
