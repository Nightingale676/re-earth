# 🌍 Project RE:Earth

A third-person environmental restoration adventure set in India in 2050. Work with ECHO, an offline AI advisor, to restore power, manage floodwater and revive native habitat so families can return to New Dawn.

Built with **Unreal Engine 5.9** for Windows / DirectX 11. This is a playable prototype for **Game for Good 2026 — Track 1: Gaming for Social Impact**.

![New Dawn story opening](docs/images/story-opening.png)

> **Simplified repairs (v0.1.1):** approach a repair control and press **E** once to resolve the entire site and turn its minimap marker green.

## 🎮 Play

[⬇️ Download Windows build — 287.7 MB](https://github.com/Nightingale676/re-earth/releases/latest/download/Project-REEarth-Windows-v0.1.1.zip) · [🌐 Project website](https://nightingale676.github.io/re-earth/)

The hosted website provides project information and downloads; the Unreal build runs on Windows.

Windows download builds are published on the [Releases page](https://github.com/Nightingale676/re-earth/releases). A standalone build must be extracted with its complete data folders before launching the included executable; do not copy the `.exe` by itself.

To play from source, install Unreal Engine **5.9**, open `Unreal/REEarth.uproject`, or run `Play REEarth.cmd`. The source launcher requires Unreal Editor to be installed. `Start Fresh REEarth.cmd` backs up the current checkpoint and starts all three repairs unresolved. Use `-EngineRoot` with `Unreal/Launch.ps1` if your engine is installed somewhere else.

## 🌱 Restore New Dawn

- 🌄 Explore a 200 × 200 metre valley connecting New Dawn, the Silent Grid and Forgotten Forest.
- ⚡ Diagnose a solar microgrid, trace safe wiring and balance essential loads through a cloud front.
- 💧 Route monsoon water without flooding neighbouring shops; retain rainwater for irrigation. The grid's irrigation feeder powers the storage pump.
- 🌿 Clear the habitat patch and reveal native planting. Repairs change debris, vegetation, lights and settlement dressing.
- 📖 Follow **The Last Signal**, a short 2050 story told through a briefing, chapter objectives, community radio messages and an ending.
- 💾 Save completed repairs automatically or with F5. In-progress experiments and player location are not saved.

## 🕹️ Controls

| Input | Action |
|---|---|
| WASD / mouse | Move / orbit camera |
| Shift / Space | Sprint / jump |
| E | Inspect or operate the displayed nearby control |
| H | Ask ECHO for an environmental hint |
| N / Enter | Story journal / continue briefing |
| M | Toggle game audio |
| T / Y | Reset an unfinished local flood / grid experiment |
| F5 / R | Save completed repairs / return to the overlook |
| Alt+F4 | Close the game |

Follow the yellow **Story destination** route. The minimap labels unfinished sites with a red `!` and completed sites with green `DONE`.

## 🤖 Meet ECHO — offline environmental AI

ECHO evaluates two trained CART decision-tree classifiers using live water and power state. The output selects a curated hint. The models run directly in Blueprint, with no internet connection, API key, Python runtime or language-model download while playing.

Each model was trained on **24,000 synthetic states** labelled by an authored hint policy and evaluated on **6,000 held-out states**. They achieved 100% agreement on that synthetic policy task. This does **not** establish real-world engineering validity or general intelligence. Narrative dialogue and habitat guidance are authored; ECHO is not a generative chatbot. Model exports, training code and limitations are in `Unreal/SourceArt/AI` and `Unreal/Scripts/train_environment_advisor.py`.

## 🛠️ Development and validation

Gameplay is compiled Blueprint content; Python scripts author and validate assets in the editor. Original procedural meshes, sound-generation scripts, compact CC0 PBR materials and character source files are included. No asset download is required to open the saved project.

Validation covers 70 live advisor predictions, nine microgrid/energy/save scenarios, flood conservation and overflow behaviour, all eight story repair combinations, journal transitions and the ending. Tests use temporary slots or disable saving in preview maps so they do not overwrite player progress. See [technical notes](Unreal/README.md) and the [demo walkthrough](Unreal/Story/DEMO.md).

The renderer uses DX11 / SM5, a 512 MB texture-streaming pool, 1K-or-lower added PBR maps and conventional shadows. Lumen, Nanite, volumetric fog and motion blur are disabled. Performance has not been benchmarked on a discrete 2 GB GPU.

## 🚧 Prototype scope

This is a short playable restoration prototype. Water and energy use simplified accelerated models. Habitat cleanup is currently a simple interaction. Character/world geometry remains stylized; community return is conveyed through radio and scenery rather than animated survivor NPCs. There is no crafting, combat or large quest system.

## 🙌 Credits

See [third-party notices](THIRD_PARTY_NOTICES.md). Epic template content retains its applicable Epic terms; MakeHuman base assets and selected ambientCG materials retain their documented CC0 terms. This repository does not relicense third-party assets.

## 📦 Build the Windows release

Run **Build Windows.cmd** with Unreal Engine 5.9 installed. The export profile uses the installed engine's prebuilt shipping target, disables editor-only/unused authoring plugins, cooks the main map and archives the runtime under `Submission/Windows`. It keeps the authoring project descriptor unchanged. See `Unreal/Package-Windows.ps1`. The tested v0.1.0 ZIP is 287.7 MB; extract all files and run `REEarth.exe`.
