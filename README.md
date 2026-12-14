# Silent Assassin | VEIL Tokyo

A two-player, first-person LAN game made with Unreal Engine 5.8 and Blender 5.3. Find the other player among 72 animated pedestrians in a neon-lit district. Each round selects one of six layouts within the same 60 m by 60 m plaza.

![The crowded district](Hunt.png)

## Windows quick start

Install Unreal Engine 5.8 in the default Epic Games directory and Visual Studio 2022 with the C++ game development workload and a Windows SDK. Clone the repository or extract it to a short path. The launchers build the C++ module on first run. Allow time for shader compilation. Run Build.cmd again after pulling source changes.

- Launch **Practice.cmd** to track a single moving decoy. The decoy never fires back.
- For a duel, put the same version on two PCs on a trusted LAN. Open **Host.cmd** on one. Once the disguise menu appears, open **Join.cmd** on the other and enter the host's local IPv4 address. Unreal uses UDP 7777.
- Both players must press Enter before a round begins. A hit on your rival scores a point. A bystander may wear exactly the same colors. Hitting one locks you out for four seconds. Scores last for the session.

| Input | Action |
| --- | --- |
| 1 / 2 | Cycle top and pants colors |
| 4 | Change character |
| 3 | After round one, select standard, closer focus or quicker recovery after a miss |
| Enter | Lock in your choices |
| WASD / Mouse | Walk and look |
| Right / Left mouse | Focus and fire |
| F6 | Toggle frame rate |
| F7 / F8 | Set render scale to 66.667% / 100% |
| Alt+F4 | Close the game |

![Character selection](Cover.png)

## Rendering

The launchers select DirectX 12, 1080p, Lumen and a 60 fps limit. NVIDIA DLSS Super Resolution is optional. The proprietary plugin is excluded from this repository. For DLSS Quality, install the matching NVIDIA Unreal 5.8 DLSS and StreamlineNGXCommon plugins in Plugins before building. Without the project plugin the launcher keeps the engine's native render scale. Frame generation is off.

## Editing

Open Veil.uproject and /Game/Metro. Layout0 through Layout5 actor tags determine which props are active. Source/Veil/Veil.cpp handles gameplay, networking, animation and HUD. This is an editor-based prototype with a crosshair and silent shot mechanic. It has no matchmaking or first-person weapon model.

SourceArt/District.blend holds the perimeter, storefronts and paving. SourceArt/Plaza.blend contains the Grove, Gallery and Arcade sets at a shared export origin. Isolate each group before editing. Their generators are District.py, Nightlife.py and Plaza.py. English sign textures come from Lettering.py. The game already includes the imported Unreal assets. The Python tools are for art development and can overwrite work.

## Character sources

The four pedestrian designs and animations are CC0 assets from Innerscene's MakeHuman-based library. The characters repeat across the crowd. Each has an idle and walk animation, with a shared idle source for the two business suits. Runtime materials tint the top and trousers independently.

- [Sam](https://www.innerscene.com/tools/library/3d-parts/relaxed-walk-sam-3d-person-animated-732f1206)
- [Maya](https://www.innerscene.com/tools/library/3d-parts/relaxed-walk-maya-3d-person-animated-2c6669a2)
- [Harper](https://www.innerscene.com/tools/library/3d-parts/relaxed-walk-harper-3d-person-animated-b504cbac)
- [Jordan](https://www.innerscene.com/tools/library/3d-parts/walk-carrying-briefcase-jordan-3d-person-animated-c805c97a)

To recreate the editable characters, run SourceArt/People/download.py with Python 3, then run Blender in background mode with SourceArt/People/crowd.py. This produces local .blend and .fbx files. Character GLBs and intermediate exports are excluded from Git. Unreal content in Content/Citizens and Content/Clothes is ready to use.
