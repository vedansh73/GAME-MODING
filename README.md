Markdown
# ModForge Pro CLI

Terminal-based CLI tool (`modforge_pro.py`) to create game mod workspaces, pick from **55 built-in features** (or add custom features) using an interactive wizard or direct commands, generate an APK archive + ZIP bundle, and serve files for download on Termux or PC.

---

## Interface Preview (Terminal Output)

### 1. `wizard` Command Interface
```text
=== ModForge Interactive Mod Builder ===
Game ka naam likhein: ZombieArena
Mode chunein [offline / custom-test] (default: offline): offline
Package name (blank = auto):

=== Available Features (55) ===
 1. Unlimited Health [toggle, default=false]
 2. God Mode / Invincibility [toggle, default=false]
 3. Instant Heal [toggle, default=false]
 4. Auto Regeneration [toggle, default=false]
 5. No Fall Damage [toggle, default=false]
 6. One Hit Kill [toggle, default=false]
 7. Damage Multiplier [slider, default=1.0]
 8. Defense / Armor Boost [slider, default=1.0]
 9. Unlimited Stamina [toggle, default=false]
10. No Hunger / Thirst [toggle, default=false]
11. Infinite Shield [toggle, default=false]
12. Revive / Respawn Instant [toggle, default=false]
13. Unlimited Ammo [toggle, default=false]
14. No Reload Needed [toggle, default=false]
15. Rapid Fire [toggle, default=false]
16. Fire Rate Multiplier [slider, default=1.0]
17. No Recoil [toggle, default=false]
18. No Spread / Perfect Accuracy [toggle, default=false]
19. Unlock All Guns / Weapons [toggle, default=false]
20. Bomb / Blast Ability [toggle, default=false]
21. Unlimited Grenades / Bombs [toggle, default=false]
22. Explosion Radius Boost [slider, default=1.0]
23. Infinite Clip Size [toggle, default=false]
24. Instant Weapon Switch [toggle, default=false]
25. Fly Mode [toggle, default=false]
26. Fly Speed Multiplier [slider, default=1.5]
27. Move Speed Boost [slider, default=1.0]
28. Sprint Speed Multiplier [slider, default=1.2]
29. Infinite Jump [toggle, default=false]
30. Jump Height Multiplier [slider, default=1.0]
31. No Clip / Walk Through Walls [toggle, default=false]
32. Low Gravity [toggle, default=false]
33. Gravity Multiplier [slider, default=1.0]
34. Super Dash / Teleport Step [toggle, default=false]
35. Anti-Knockback [toggle, default=false]
36. Water Walk / Swim Boost [toggle, default=false]
37. Unlimited Coins / Cash [toggle, default=false]
38. Unlimited Gems / Currency [toggle, default=false]
39. Free Shop / Zero Cost [toggle, default=false]
40. XP / Level Multiplier [slider, default=1.0]
41. Unlock All Levels / Stages [toggle, default=false]
42. Unlock All Skins / Outfits [toggle, default=false]
43. Drop Rate Multiplier [slider, default=1.0]
44. Unlimited Inventory Weight [toggle, default=false]
45. Show Mod Menu Overlay [toggle, default=true]
46. Camera FOV Slider [slider, default=75.0]
47. Free Cam / Drone View [toggle, default=false]
48. Time Scale / Game Speed [slider, default=1.0]
49. Freeze Enemies / AI [toggle, default=false]
50. Disable Enemy Sight [toggle, default=false]
51. Highlight Items / Loot [toggle, default=false]
52. Minimap / Radar Overlay [toggle, default=false]
53. FPS Counter Overlay [toggle, default=true]
54. Disable Fog / Clear Weather [toggle, default=false]
55. Auto Collect Loot / Coins [toggle, default=false]

Numbers likhein (e.g. 1,2,13,25 ya 1-20) ya 'all' likhein sabhi 55 features ke liye:
Kaun-kaun se features add karne hain?: 1,2,13,19,20,25,27
Koi extra custom feature naam likhna hai? (nahi to Enter dabayein): Super Magnet

[+] Total features configured: 8
[+] Workspace folder: mods_workspace/zombiearena
[+] APK archive ready: dist_bundles/zombiearena_mod.apk
[+] ZIP bundle ready:  dist_bundles/zombiearena_mod_bundle.zip
2. serve Command Interface
Plaintext
[+] Serving files from /path/to/repo/dist_bundles
[+] Termux / PC download URL: [http://192.168.1.15:8080/](http://192.168.1.15:8080/)
[*] Stop karne ke liye Ctrl+C dabayein.
All Commands
1. Interactive Mod Wizard (wizard)
Game ka naam puchta hai, sabhi 55 features dikhata hai, selected/custom features add karta hai, aur workspace + APK archive + ZIP bundle banata hai:

Bash
python3 modforge_pro.py wizard
2. Show All 55 Built-In Features (catalog)
Poori 55 features ki numbered list dikhata hai:

Bash
python3 modforge_pro.py catalog
3. Initialize Project (init)
Game ke naam se workspace (mods_workspace/<slug>/), mod.json, FEATURES.md, android_mod/jni/mod_menu.c, aur apk_build/ banata hai:

Bash
python3 modforge_pro.py init "Game Name"
python3 modforge_pro.py init "Game Name" --mode offline --pkg com.example.game
4. Add All 55 Features (add-all)
Kisi game project mein sabhi 55 catalog features ek saath add karta hai:

Bash
python3 modforge_pro.py add-all "Game Name"
5. Add Custom Feature (add)
Apni marzi ka naya feature (toggle ya slider) add karta hai:

Bash
python3 modforge_pro.py add "Game Name" "Instant Reload" --type toggle --default false
python3 modforge_pro.py add "Game Name" "Run Speed" --type slider --default 2.0
6. Build APK Archive & ZIP Bundle (build)
dist_bundles/<slug>_mod.apk aur dist_bundles/<slug>_mod_bundle.zip generate karta hai:

Bash
python3 modforge_pro.py build "Game Name"
7. Start Download Server (serve)
Local HTTP server start karta hai taaki same network par Termux ya PC se files download ki ja sakein:

Bash
python3 modforge_pro.py serve --port 8080
Termux ya PC se download karne ke liye:

Bash
curl -O http://<PC_IP>:8080/<slug>_mod_bundle.zip
curl -O http://<PC_IP>:8080/<slug>_mod.apk
Generated Folder Structure
Plaintext
mods_workspace/<slug>/
├── mod.json
├── FEATURES.md
├── README.md
├── android_mod/
│   └── jni/
│       └── mod_menu.c
└── apk_build/
    ├── AndroidManifest.xml
    ├── assets/
    │   └── mod_config.json
    └── res/
        └── values/
            └── strings.xml

dist_bundles/
├── <slug>_mod.apk
└── <slug>_mod_bundle.zip
Important Notes
Use only on your own projects or authorized offline testing builds; modifying online multiplayer games can violate terms and trigger anti-cheat bans.

Connecting feature state variables (g_state) to actual game functions/offsets and building/signing an installable Android APK for a real device require target-specific integration and Android build/signing tools.
