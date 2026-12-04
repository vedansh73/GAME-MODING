Markdown
# ModForge Pro CLI

A single-file Python CLI tool (`modforge_pro.py`) to build game mod workspaces, choose from **55 built-in features** (or add custom features), test your configured mod features in a built-in **Playable Terminal Arena**, generate an APK archive + ZIP bundle, and host a browser/terminal download page for PC or Termux.

---

## Requirements
- Python **3.10+** (no external `pip` libraries required)
- Works on **Linux (Kali/Ubuntu/WSL)**, **Windows**, **macOS**, and **Termux (Android)**

---

## Quick Start

```bash
git clone [https://github.com/vedansh73/GAME-MODING.git](https://github.com/vedansh73/GAME-MODING.git)
cd GAME-MODING
python3 modforge_pro.py wizard
How Each Command Works
1. wizard — Interactive All-in-One Mod Builder
Asks for your game name, mode, and optional package name, prints all 55 features, lets you select features by number (1,2,13,25), range (1-20), or all, accepts extra custom feature names, and automatically builds the workspace, .apk archive, and .zip bundle.

Bash
python3 modforge_pro.py wizard
Terminal Interface Preview:

Plaintext
=== ModForge Interactive Mod Builder ===
Enter game name: Indian Bike Driving 3D
Select mode [offline / custom-test] (default: offline): offline
Package name (blank for auto):

=== Available Features (55) ===
 1. Unlimited Health [toggle, default=false]
 2. God Mode / Invincibility [toggle, default=false]
 ...
55. Auto Collect Loot / Coins [toggle, default=false]

Enter numbers (e.g. 1,2,13,25 or 1-20) or type 'all' for all 55 features:
Which features do you want to add?: 1,2,13,19,20,25,27
Any extra custom feature name? (press Enter to skip): Super Nitro

[+] Total features configured: 8
[+] Workspace folder: mods_workspace/indian_bike_driving_3d
[+] APK archive ready: dist_bundles/indian_bike_driving_3d_mod.apk
[+] ZIP bundle ready:  dist_bundles/indian_bike_driving_3d_mod_bundle.zip
2. catalog — View All 55 Built-In Features
Displays the complete numbered list of all 55 built-in toggles and sliders across Combat, Ammo/Guns/Explosives, Movement/Physics, Economy/Progression, and Visuals/World.

Bash
python3 modforge_pro.py catalog
3. init — Create a Game Mod Workspace
Creates mods_workspace/<game_slug>/ with mod.json, FEATURES.md, README.md, android_mod/jni/mod_menu.c, and apk_build/ scaffold files.

Bash
python3 modforge_pro.py init "MyGame"
python3 modforge_pro.py init "MyGame" --mode offline --pkg com.modforge.mygame
4. add-all — Add All 55 Features at Once
Adds all 55 built-in features from the catalog into the specified game's workspace and updates its C state template and APK config.

Bash
python3 modforge_pro.py add-all "MyGame"
5. add — Add a Single Custom Feature
Adds a custom toggle or slider feature to the game workspace without removing existing features.

Bash
python3 modforge_pro.py add "MyGame" "Infinite Nitro" --type toggle --default false
python3 modforge_pro.py add "MyGame" "Car Speed Multiplier" --type slider --default 2.5
6. build — Package APK Archive & ZIP Bundle
Packages AndroidManifest.xml, strings.xml, and assets/mod_config.json into dist_bundles/<slug>_mod.apk and creates a full downloadable archive at dist_bundles/<slug>_mod_bundle.zip (containing both the APK archive and the entire workspace folder).

Bash
python3 modforge_pro.py build "MyGame"
7. play — Playable Terminal Test Arena (PC & Termux)
Launches an interactive terminal game that reads your game's mod.json and activates configured features (Unlimited Health, God Mode, One Hit Kill, Unlimited Ammo, Fly Mode, Bomb / Blast Ability, Unlock All Guns / Weapons, Unlimited Coins / Cash) in real time.

Bash
python3 modforge_pro.py play "MyGame"
Playable Arena Interface Preview:

Plaintext
=== ModForge Playable Arena: MyGame ===
Commands: [a] Attack  [b] Bomb/Blast  [f] Toggle Fly  [w] Switch Gun  [e] Next Wave  [q] Quit

HP: INF | Ammo: INF | Coins: INF | Enemies: 3 | Fly: ON (Alt=0) | Gun: Pistol
Action [a/b/f/w/e/q]: w
[*] Equipped weapon: Rifle
Action [a/b/f/w/e/q]: b
[+] Bomb blast cleared 3 enemy(s)!
8. serve — Easy Download Page for Browser, PC & Termux
Starts a local HTTP server with an HTML download page listing every .apk and .zip file inside dist_bundles/ so anyone on the same Wi-Fi/LAN can download with one click or a single command.

Bash
python3 modforge_pro.py serve --port 8080
How to Download from Another Device / Termux:

Browser (Phone/PC): Open http://<YOUR_IP>:8080/ and click any file button to download.

Termux / Terminal:

Bash
curl -O http://<YOUR_IP>:8080/<slug>_mod_bundle.zip
curl -O http://<YOUR_IP>:8080/<slug>_mod.apk
Generated Directory Structure
Plaintext
mods_workspace/<game_slug>/
├── mod.json                     # Selected features & metadata
├── FEATURES.md                  # Numbered checklist of active features
├── README.md                    # Workspace summary
├── android_mod/
│   └── jni/
│       └── mod_menu.c           # C struct & feature placeholder template
└── apk_build/
    ├── AndroidManifest.xml
    ├── assets/
    │   └── mod_config.json
    └── res/
        └── values/
            └── strings.xml

dist_bundles/
├── <game_slug>_mod.apk          # Packaged APK archive (manifest + resources + config)
└── <game_slug>_mod_bundle.zip   # Complete downloadable ZIP (APK + workspace files)
Important Notes
Authorized & Offline Use Only: Use this tool only on your own projects or offline local testing; modifying online multiplayer games violates terms of service and can trigger anti-cheat bans.

Native Game Integration & APK Signing: The play command runs the built-in terminal test game. Connecting C state variables (g_state) to a compiled third-party game or installing an APK on a real Android phone requires target-specific integration and proper Android build/signing tools (apktool + apksigner).
