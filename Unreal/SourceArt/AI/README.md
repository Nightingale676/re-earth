# ECHO environmental advisor model card

ECHO is an offline supervised decision-tree classifier, compiled into Blueprint. Its input is the live water or microgrid controller state. Its output is a curated hint class. It does not generate free text or use an LLM.

Training: 24,000 synthetic labelled states per model, fixed seed 20261214. Labels imitate the authored environmental hint policy in train_environment_advisor.py. Each model achieved 100% agreement on 6,000 independently generated held-out states. These synthetic results do not demonstrate real-world engineering accuracy, general intelligence or performance outside this game.

Runtime: water model 57 tree nodes, grid model 41. Runs only when H is requested, with a one-second repeat guard. No external Python, package install, GPU model memory, internet connection or API key is needed while playing. Habitat guidance is authored; the two learned models cover water and power only. The feature advises and never automatically changes controls or saves.

Reproduce: run Scripts/train_environment_advisor.py with Blender Python/NumPy, then Scripts/build_environment_advisor.py and Scripts/validate_environment_advisor.py with UnrealEditor-Cmd. The exported JSON trees are the source for the Blueprint inference graph. 70 native Blueprint test cases match the export and verify that the player checkpoint file remains unchanged. The actual game-rendered HUD was inspected in Validation/art/advisor-preview.png.
