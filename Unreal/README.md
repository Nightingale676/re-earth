# Unreal Engine project notes

Use Unreal Engine **5.9** and open `REEarth.uproject`. The saved default map is `/Game/REEarth/Maps/NewDawnValley`; gameplay is compiled Blueprint content. Editor Python is needed only for asset authoring and validation, not while playing.

For an editor-backed game window, run `Play.cmd`. `Launch.ps1` accepts `-EngineRoot 'C:\path\to\UE_5.9'`. The repository-root `Start Fresh REEarth.cmd` backs up the active checkpoint before starting all three repairs unresolved; close the game before using it. This launcher is different from a standalone packaged executable.

## Runtime architecture

| Blueprint | Responsibility |
|---|---|
| BP_ValleyExplorer / BP_RECameraManager | Possessed third-person character and camera |
| BP_ValleyGameMode / BP_ValleyHUD | Game composition, repair status, map and Canvas UI |
| BP_FloodController | Finite water-volume routing, overflow, recovery and retained-water goal |
| BP_MicrogridController | Safe wiring, solar/cloud cycle, battery, loads and food cooling |
| BP_REProgressManager / BP_RESaveGame | Schema-1 completion checkpoints |
| BP_REExperience | Shared nearest interaction selection and state-driven audio |
| BP_ECHOAdvisor | On-demand trained water/power decision-tree inference |
| BP_RECampaign | Briefing, journal, chapter routing, radio messages and before/after scenery |

Production Blueprints are under `Content/REEarth/Valley/Blueprints`. The reusable field-note actor is under `Content/REEarth/Blueprints`. Unreal units are centimetres. Baked meshes can be replaced independently while keeping controller positions and collision dimensions.

## Authoring

- `Scripts/valley_geometry.py`, `build_valley.py`: seeded world and modular procedural mesh toolkit.
- `Scripts/blueprints.py`, `blueprint_runtime_tools.py`: editor Blueprint graph helpers.
- `Scripts/build_flood_controller.py`, `build_microgrid.py`, `build_progress_manager.py`: repair simulation and persistence.
- `Scripts/build_experience.py`, `generate_game_audio.py`, `soften_footsteps.py`: interaction selection and original audio placeholders.
- `Scripts/train_environment_advisor.py`, `build_environment_advisor.py`: reproducible CART model export and Blueprint inference. Training uses NumPy available through Blender Python; playing does not.
- `Scripts/build_campaign.py`, `story_geometry.py`, `integrate_campaign_hud.py`, `finish_story_visuals.py`: the authored New Dawn narrative and world stages. Content is in `Story/new_dawn.json`.
- `Scripts/download_realistic_pack.py`, `apply_realistic_pack.py`: five ambientCG CC0 packs, 15 PBR maps and separate building surface slots. Included assets work offline.

Many builders deliberately preserve existing assets. They are authoring tools, not a single clean rebuild pipeline; inspect their guards before replacing a saved asset. Keep hand-authored work in a separate map or backup before rebuilding. Blender is needed only for the optional character/audio/texture-generation sources.

## Validation

Run the relevant Python script through `UnrealEditor-Cmd.exe REEarth.uproject -run=pythonscript -script=FULL_PATH -unattended -nullrhi -nosound -nop4 -corelimit=4`.

- `validate_flood_simulation.py`: routing, conservation, storage bounds, overflow and recovery.
- `validate_microgrid.py`: nine circuit/energy/coupling/checkpoint scenarios using a temporary save slot.
- `validate_environment_advisor.py`: 70 live Blueprint inference/message checks; player-save hash remains unchanged.
- `validate_campaign.py`: 13 story/state/control checks including every repair combination, route, scene visibility, journal and ending. Native preview managers cannot save player progress.
- `validate_realistic_pack.py`: texture settings, material slots, preserved spawn, controllers and problem tags.

Headless checks do not validate visible rendering or actual keyboard interaction. Native DX11 game previews were used to inspect the map/HUD, ECHO card, story opening/ending and damaged/restored scenery. Validation maps and local screenshots/logs are generated outputs and are not required to play the source project.

## Simulation and saves

The monsoon begins with 120,000 L. Completion requires a dry courtyard/street and at least 6,000 L retained. The stepwell capacity is 16,000 L; overflow returns to the street. The wetland route works without electricity. The storage pump requires the microgrid's irrigation feeder.

The microgrid supplies 8 kW in sun and 1.5 kW during a 24-second cloud. Irrigation requests 3 kW, cold storage 2 kW and lights 1 kW. The battery capacity is 0.25 kWh with accelerated energy accounting. Essential feeders must survive 23 seconds of cloud with food at or below 5 C. This is a game model, not an engineering simulator.

`REEarth_Phase1.sav` remembers completed flood, grid and habitat repairs, not intermediate experiments or player position. Source/editor-backed play stores it under `Saved/SaveGames`; packaged games use Unreal's user-save directory. Story state is derived from these flags without changing the save schema. Mute is session-only.

## Rendering and known scope

DX11 / SM5, no Lumen, Nanite, volumetric fog or motion blur; conventional sun shadows, 85% render scale and a 512 MB streaming pool. Added colour/normal PBR maps are capped at 1K and roughness at 512. No displacement is used. A specific discrete 2 GB GPU has not been benchmarked.

The world and character remain stylized. Habitat cleanup is a simple interaction; community return uses authored radio and scene dressing, not animated NPCs. There is no crafting/combat system. The AI is a local classifier, not an LLM. See the root README, model card, credits and `Story/DEMO.md` for submission-facing details.
