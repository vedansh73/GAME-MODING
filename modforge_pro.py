import argparse
import functools
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import socket
import zipfile

WORKSPACE_DIR = Path("mods_workspace")
DIST_DIR = Path("dist_bundles")

# 55 built-in features across combat, movement, survival, weapons, visuals, and utilities
FEATURE_CATALOG: list[tuple[str, str, str]] = [
    # Combat & Survival (1-12)
    ("Unlimited Health", "toggle", "false"),
    ("God Mode / Invincibility", "toggle", "false"),
    ("Instant Heal", "toggle", "false"),
    ("Auto Regeneration", "toggle", "false"),
    ("No Fall Damage", "toggle", "false"),
    ("One Hit Kill", "toggle", "false"),
    ("Damage Multiplier", "slider", "1.0"),
    ("Defense / Armor Boost", "slider", "1.0"),
    ("Unlimited Stamina", "toggle", "false"),
    ("No Hunger / Thirst", "toggle", "false"),
    ("Infinite Shield", "toggle", "false"),
    ("Revive / Respawn Instant", "toggle", "false"),
    # Ammo, Guns & Explosives (13-24)
    ("Unlimited Ammo", "toggle", "false"),
    ("No Reload Needed", "toggle", "false"),
    ("Rapid Fire", "toggle", "false"),
    ("Fire Rate Multiplier", "slider", "1.0"),
    ("No Recoil", "toggle", "false"),
    ("No Spread / Perfect Accuracy", "toggle", "false"),
    ("Unlock All Guns / Weapons", "toggle", "false"),
    ("Bomb / Blast Ability", "toggle", "false"),
    ("Unlimited Grenades / Bombs", "toggle", "false"),
    ("Explosion Radius Boost", "slider", "1.0"),
    ("Infinite Clip Size", "toggle", "false"),
    ("Instant Weapon Switch", "toggle", "false"),
    # Movement & Physics (25-36)
    ("Fly Mode", "toggle", "false"),
    ("Fly Speed Multiplier", "slider", "1.5"),
    ("Move Speed Boost", "slider", "1.0"),
    ("Sprint Speed Multiplier", "slider", "1.2"),
    ("Infinite Jump", "toggle", "false"),
    ("Jump Height Multiplier", "slider", "1.0"),
    ("No Clip / Walk Through Walls", "toggle", "false"),
    ("Low Gravity", "toggle", "false"),
    ("Gravity Multiplier", "slider", "1.0"),
    ("Super Dash / Teleport Step", "toggle", "false"),
    ("Anti-Knockback", "toggle", "false"),
    ("Water Walk / Swim Boost", "toggle", "false"),
    # Economy, Items & Progression (37-44)
    ("Unlimited Coins / Cash", "toggle", "false"),
    ("Unlimited Gems / Currency", "toggle", "false"),
    ("Free Shop / Zero Cost", "toggle", "false"),
    ("XP / Level Multiplier", "slider", "1.0"),
    ("Unlock All Levels / Stages", "toggle", "false"),
    ("Unlock All Skins / Outfits", "toggle", "false"),
    ("Drop Rate Multiplier", "slider", "1.0"),
    ("Unlimited Inventory Weight", "toggle", "false"),
    # Visuals, Camera & World (45-55)
    ("Show Mod Menu Overlay", "toggle", "true"),
    ("Camera FOV Slider", "slider", "75.0"),
    ("Free Cam / Drone View", "toggle", "false"),
    ("Time Scale / Game Speed", "slider", "1.0"),
    ("Freeze Enemies / AI", "toggle", "false"),
    ("Disable Enemy Sight", "toggle", "false"),
    ("Highlight Items / Loot", "toggle", "false"),
    ("Minimap / Radar Overlay", "toggle", "false"),
    ("FPS Counter Overlay", "toggle", "true"),
    ("Disable Fog / Clear Weather", "toggle", "false"),
    ("Auto Collect Loot / Coins", "toggle", "false"),
]


def slugify(name: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", name.strip()).strip("_").lower()
    return slug or "custom_game"


def c_ident(name: str) -> str:
    ident = re.sub(r"[^a-zA-Z0-9_]+", "_", name.strip()).strip("_").lower()
    if not ident or ident[0].isdigit():
        ident = f"feat_{ident}"
    return ident


def get_game_dir(game_name: str) -> Path:
    return WORKSPACE_DIR / slugify(game_name)


def init_project(game_name: str, mode: str = "offline", package_name: str | None = None) -> Path:
    gdir = get_game_dir(game_name)
    gdir.mkdir(parents=True, exist_ok=True)
    cfg_path = gdir / "mod.json"

    pkg = package_name or f"com.modforge.{gdir.name}"
    if cfg_path.exists():
        data = json.loads(cfg_path.read_text(encoding="utf-8"))
        data["display_name"] = game_name
        data["mode"] = mode
        data["package_name"] = pkg
    else:
        data = {
            "display_name": game_name,
            "slug": gdir.name,
            "package_name": pkg,
            "mode": mode,
            "features": [],
        }

    cfg_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    sync_project_files(gdir, data)
    return gdir


def add_feature_to_data(data: dict, feature_name: str, ftype: str = "toggle", default_val: str = "false") -> None:
    existing = {f["name"].lower() for f in data.get("features", [])}
    clean_name = feature_name.strip()
    if clean_name and clean_name.lower() not in existing:
        data.setdefault("features", []).append({
            "name": clean_name,
            "type": ftype,
            "default": str(default_val),
        })


def add_feature(game_name: str, feature: str, ftype: str = "toggle", default_val: str = "false") -> Path:
    gdir = get_game_dir(game_name)
    if not (gdir / "mod.json").exists():
        init_project(game_name)
    data = json.loads((gdir / "mod.json").read_text(encoding="utf-8"))
    add_feature_to_data(data, feature, ftype, default_val)
    (gdir / "mod.json").write_text(json.dumps(data, indent=2), encoding="utf-8")
    sync_project_files(gdir, data)
    return gdir


def add_all_catalog_features(game_name: str) -> Path:
    gdir = get_game_dir(game_name)
    if not (gdir / "mod.json").exists():
        init_project(game_name)
    data = json.loads((gdir / "mod.json").read_text(encoding="utf-8"))
    for fname, ftype, dval in FEATURE_CATALOG:
        add_feature_to_data(data, fname, ftype, dval)
    (gdir / "mod.json").write_text(json.dumps(data, indent=2), encoding="utf-8")
    sync_project_files(gdir, data)
    return gdir


def sync_project_files(gdir: Path, data: dict) -> None:
    title = data["display_name"]
    pkg = data["package_name"]
    mode = data.get("mode", "offline")
    features = data.get("features", [])

    # 1. C++ Mod Menu State & Feature Handler
    cpp_dir = gdir / "android_mod" / "jni"
    cpp_dir.mkdir(parents=True, exist_ok=True)

    struct_fields = ["    bool menu_visible;"]
    init_vals = ["true"]
    apply_lines = []

    for idx, f in enumerate(features, 1):
        field = f"{c_ident(f['name'])}_{idx}"
        if f["type"] == "slider":
            try:
                num = float(f["default"])
            except ValueError:
                num = 1.0
            struct_fields.append(f"    float {field}; // {f['name']}")
            init_vals.append(f"{num}f")
            apply_lines.append(
                f"    // [{idx}] {f['name']} (slider): g_state.{field}"
            )
        else:
            bval = "true" if str(f["default"]).lower() == "true" else "false"
            struct_fields.append(f"    bool {field}; // {f['name']}")
            init_vals.append(bval)
            apply_lines.append(
                f"    // [{idx}] {f['name']} (toggle): g_state.{field}"
            )

    cpp_code = f'''#include <stdbool.h>

typedef struct {{
{chr(10).join(struct_fields)}
}} ModMenuState;

static ModMenuState g_state = {{
    {", ".join(init_vals)}
}};

void modforge_apply_features(void) {{
{chr(10).join(apply_lines) if apply_lines else "    // No features selected yet"}
    (void)g_state;
}}
'''
    (cpp_dir / "mod_menu.c").write_text(cpp_code, encoding="utf-8")

    # 2. Android APK Build Scaffold
    apk_scaffold = gdir / "apk_build"
    (apk_scaffold / "res" / "values").mkdir(parents=True, exist_ok=True)
    (apk_scaffold / "assets").mkdir(parents=True, exist_ok=True)

    manifest = f'''<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    package="{pkg}">
    <application android:label="{title} Mod">
        <activity android:name=".MainActivity" android:exported="true">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
    </application>
</manifest>
'''
    (apk_scaffold / "AndroidManifest.xml").write_text(manifest, encoding="utf-8")
    (apk_scaffold / "res" / "values" / "strings.xml").write_text(
        f'<resources><string name="app_name">{title} Mod</string></resources>\n',
        encoding="utf-8",
    )
    (apk_scaffold / "assets" / "mod_config.json").write_text(
        json.dumps(data, indent=2), encoding="utf-8"
    )

    # 3. Feature List & README
    feat_lines = [
        f"{i}. **{f['name']}** (`type={f['type']}`, `default={f['default']}`)"
        for i, f in enumerate(features, 1)
    ] or ["- Koi feature select nahi hua."]

    (gdir / "FEATURES.md").write_text(
        f"# {title} — Selected Mod Features ({len(features)})\n\n"
        + "\n".join(feat_lines)
        + "\n",
        encoding="utf-8",
    )
    (gdir / "README.md").write_text(
        f"# {title} Mod Workspace\n\n"
        f"- **Package Name:** `{pkg}`\n"
        f"- **Mode:** `{mode}`\n"
        f"- **Total Features:** `{len(features)}`\n\n"
        "## Generated Files\n"
        "- `mod.json` — Feature configuration\n"
        "- `FEATURES.md` — Readable feature checklist\n"
        "- `android_mod/jni/mod_menu.c` — C state & hook placeholder template\n"
        "- `apk_build/` — Manifest, strings, and bundled `assets/mod_config.json`\n",
        encoding="utf-8",
    )


def build_apk_and_zip(game_name: str) -> tuple[Path, Path]:
    gdir = get_game_dir(game_name)
    if not (gdir / "mod.json").exists():
        init_project(game_name)

    data = json.loads((gdir / "mod.json").read_text(encoding="utf-8"))
    sync_project_files(gdir, data)

    DIST_DIR.mkdir(parents=True, exist_ok=True)
    apk_scaffold = gdir / "apk_build"
    apk_path = DIST_DIR / f"{gdir.name}_mod.apk"
    zip_path = DIST_DIR / f"{gdir.name}_mod_bundle.zip"

    with zipfile.ZipFile(apk_path, "w", compression=zipfile.ZIP_DEFLATED) as apk_zf:
        for file_path in apk_scaffold.rglob("*"):
            if file_path.is_file():
                apk_zf.write(file_path, arcname=str(file_path.relative_to(apk_scaffold)))

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as bundle_zf:
        bundle_zf.write(apk_path, arcname=apk_path.name)
        for file_path in gdir.rglob("*"):
            if file_path.is_file():
                bundle_zf.write(file_path, arcname=f"workspace/{file_path.relative_to(gdir)}")

    return apk_path, zip_path


def print_catalog() -> None:
    print(f"\n=== Available Features ({len(FEATURE_CATALOG)}) ===")
    for idx, (name, ftype, dval) in enumerate(FEATURE_CATALOG, 1):
        print(f"{idx:2d}. {name} [{ftype}, default={dval}]")
    print()


def parse_selection(raw: str) -> list[int]:
    cleaned = raw.strip().lower()
    if cleaned in ("all", "*"):
        return list(range(1, len(FEATURE_CATALOG) + 1))
    selected: list[int] = []
    for part in cleaned.split(","):
        token = part.strip()
        if not token:
            continue
        if "-" in token:
            bounds = token.split("-", 1)
            if bounds[0].isdigit() and bounds[1].isdigit():
                start, end = int(bounds[0]), int(bounds[1])
                step = 1 if start <= end else -1
                for n in range(start, end + step, step):
                    if 1 <= n <= len(FEATURE_CATALOG) and n not in selected:
                        selected.append(n)
        elif token.isdigit():
            n = int(token)
            if 1 <= n <= len(FEATURE_CATALOG) and n not in selected:
                selected.append(n)
    return selected


def interactive_wizard() -> None:
    print("=== ModForge Interactive Mod Builder ===")
    game_name = input("Game ka naam likhein: ").strip()
    if not game_name:
        print("[-] Game ka naam khali nahi ho sakta.")
        return

    mode_in = input("Mode chunein [offline / custom-test] (default: offline): ").strip().lower()
    mode = mode_in if mode_in in ("offline", "custom-test") else "offline"
    pkg_in = input("Package name (blank = auto): ").strip()
    pkg = pkg_in if pkg_in else None

    gdir = init_project(game_name, mode=mode, package_name=pkg)
    data = json.loads((gdir / "mod.json").read_text(encoding="utf-8"))

    print_catalog()
    print("Numbers likhein (e.g. 1,2,13,25 ya 1-20) ya 'all' likhein sabhi 55 features ke liye:")
    choice = input("Kaun-kaun se features add karne hain?: ").strip()

    indices = parse_selection(choice)
    for idx in indices:
        fname, ftype, dval = FEATURE_CATALOG[idx - 1]
        add_feature_to_data(data, fname, ftype, dval)

    extra = input("Koi extra custom feature naam likhna hai? (nahi to Enter dabayein): ").strip()
    if extra:
        for custom_item in [x.strip() for x in extra.split(",") if x.strip()]:
            add_feature_to_data(data, custom_item, "toggle", "false")

    (gdir / "mod.json").write_text(json.dumps(data, indent=2), encoding="utf-8")
    sync_project_files(gdir, data)

    apk_p, zip_p = build_apk_and_zip(game_name)
    print(f"\n[+] Total features configured: {len(data['features'])}")
    print(f"[+] Workspace folder: {gdir}")
    print(f"[+] APK archive ready: {apk_p}")
    print(f"[+] ZIP bundle ready:  {zip_p}")


def get_local_ip() -> str:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"


def serve_downloads(port: int = 8080) -> None:
    DIST_DIR.mkdir(parents=True, exist_ok=True)
    handler = functools.partial(SimpleHTTPRequestHandler, directory=str(DIST_DIR.resolve()))
    server = ThreadingHTTPServer(("0.0.0.0", port), handler)
    ip = get_local_ip()
    print(f"[+] Serving files from {DIST_DIR.resolve()}")
    print(f"[+] Termux / PC download URL: http://{ip}:{port}/")
    print("[*] Stop karne ke liye Ctrl+C dabayein.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[+] Server band ho gaya.")
    finally:
        server.server_close()


def main() -> None:
    parser = argparse.ArgumentParser(description="ModForge Pro CLI - 55 Features, Wizard, APK Archive & Download Server")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("wizard", help="Interactive prompt: asks game name, shows 55 features, builds mod & APK/ZIP")
    sub.add_parser("catalog", help="Show all 55 built-in features")

    p_init = sub.add_parser("init", help="Create game mod project")
    p_init.add_argument("game_name", help="Game name")
    p_init.add_argument("--mode", choices=["offline", "custom-test"], default="offline")
    p_init.add_argument("--pkg", default=None, help="Android package name")

    p_all = sub.add_parser("add-all", help="Add all 55 built-in features to a game")
    p_all.add_argument("game_name", help="Game name")

    p_add = sub.add_parser("add", help="Add one or more custom features")
    p_add.add_argument("game_name", help="Game name")
    p_add.add_argument("feature", help="Feature name")
    p_add.add_argument("--type", choices=["toggle", "slider"], default="toggle")
    p_add.add_argument("--default", default="false")

    p_build = sub.add_parser("build", help="Generate APK archive and ZIP bundle")
    p_build.add_argument("game_name", help="Game name")

    p_serve = sub.add_parser("serve", help="Start local HTTP server for Termux or PC download")
    p_serve.add_argument("--port", type=int, default=8080)

    args = parser.parse_args()
    if args.cmd == "wizard":
        interactive_wizard()
    elif args.cmd == "catalog":
        print_catalog()
    elif args.cmd == "init":
        out = init_project(args.game_name, args.mode, args.pkg)
        print(f"[+] Workspace ready: {out}")
    elif args.cmd == "add-all":
        out = add_all_catalog_features(args.game_name)
        print(f"[+] All 55 catalog features added to: {out}")
    elif args.cmd == "add":
        out = add_feature(args.game_name, args.feature, args.type, args.default)
        print(f"[+] Feature '{args.feature}' added to: {out}")
    elif args.cmd == "build":
        apk_p, zip_p = build_apk_and_zip(args.game_name)
        print(f"[+] Built APK archive: {apk_p}")
        print(f"[+] Built ZIP bundle:  {zip_p}")
    elif args.cmd == "serve":
        serve_downloads(args.port)


if __name__ == "__main__":
    main()
