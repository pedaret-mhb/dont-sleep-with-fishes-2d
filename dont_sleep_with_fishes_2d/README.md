# Don't Sleep With The Fishes 2D

A 2D pixel-art survival game inspired by the original 3D indie game "Don't Sleep With The Fishes".

## Game Overview

You're stranded on a small raft in the middle of the ocean. Manage your vital stats, fish for food, collect and purify water, craft tools, and survive long enough to escape or be rescued.

### Vital Stats (5 to manage)
- **Health** - Physical condition. Zero = death.
- **Hunger** - Need food regularly. Fish, cook, make soup.
- **Thirst** - Critical! Salt water kills. Purify or collect rain.
- **Sanity** - Mental state. Nightmares, isolation, horrors reduce it.
- **Energy** - Stamina for actions. Sleep to restore.

## Controls

| Key | Action |
|-----|--------|
| **F** | Go fishing |
| **W** | Collect salt water |
| **P** | Purify water (needs fire + container) |
| **C** | Open crafting menu |
| **I** | Open inventory |
| **S** | Sleep (night or when tired) |
| **U** | Raft upgrades (in crafting) |
| **ESC** | Pause menu |
| **F5** | Quick save |
| **F9** | Quick load |

## Gameplay Features

### Survival Mechanics
- **Day/Night Cycle** - Different events and dangers
- **Dynamic Events** - 20+ random encounters (sharks, storms, debris, ships, whales)
- **Fishing System** - Better tools = better catches
- **Water Management** - Salt water → Purified water → Soup
- **Crafting** - 12 recipes from basic tools to rescue signals

### Items (40+)
- **Food**: Raw/Cooked Fish, Fish Soup, Canned Food, Rations, Seaweed, Seabird
- **Water**: Salt Water, Purified Water, Rain Water, Coconut Water
- **Medical**: Medicine, Bandages, Painkillers, Antibiotics, Herbs
- **Tools**: Knife, Fishing Rod, Spear, Rain Catcher, Lighter, Flare Gun, Binoculars, Compass, Repair Kit, Shark Repellent
- **Materials**: Wood, Cloth, Rope, Metal Scrap, Plastic, Tape, Chemicals, Electronics, Bones, Containers
- **Special**: Distress Signal, Map Fragments (4), Captain's Log, Mysterious Artifact

### Raft Upgrades (6)
1. **Reinforced Hull** - Less storm damage
2. **Shelter** - Better sleep, cold protection
3. **Storage** - +10 inventory slots
4. **Fishing Rack** - Passive fish income
5. **Water Tank** - Auto-collects rain
6. **Signal Tower** - Higher rescue chance

### Win Conditions
- **Rescue** - Signal fire, flare gun, or radio
- **Escape** - Paddle to land or build sail
- **TRUE ENDING** - Collect all 4 Map Fragments + Captain's Log + Artifact

## Building the Game

### Requirements
- Python 3.8+
- pygame 2.5+

### Install Dependencies
```bash
pip install -r requirements.txt
```

### Run from Source
```bash
cd src
python main.py
```

### Build Windows Executable (.exe)

**On Windows:**
```bash
cd build
python build_exe.py
```

This creates:
- `dist/DontSleepWithTheFishes.exe` - Standalone executable (~15-25 MB)
- `dist/install.bat` - Windows installer (creates shortcuts)
- `dist/play.bat` - Simple launcher
- `dist/DontSleepWithTheFishes_Portable.zip` - Portable package

**On Linux (cross-compile for Windows):**
```bash
# Install wine and pyinstaller for Windows
sudo apt install wine64
pip install pyinstaller

# Build with wine
cd build
wine python build_exe.py
```

Or use GitHub Actions for automated Windows builds.

### Build Linux Executable
```bash
cd build
python build_exe.py  # Will detect Linux and build for Linux
```

## Project Structure

```
dont_sleep_with_fishes_2d/
├── assets/
│   ├── sprites/       # (Generated programmatically)
│   ├── fonts/         # (Uses system fonts)
│   └── sounds/        # (Not implemented yet)
├── src/
│   ├── config.py      # All game data: items, events, recipes, constants
│   ├── core.py        # Game logic: Player, Inventory, Time, Events
│   ├── ui.py          # UI system: panels, buttons, inventory, crafting
│   ├── render.py      # Rendering: pixel art generation, backgrounds, particles
│   └── main.py        # Entry point, game loop
├── build/
│   └── build_exe.py   # PyInstaller build script
├── requirements.txt
└── README.md
```

## Game Design Notes

### Faithful to Original
- Same 5-stat survival system (Health/Hunger/Thirst/Sanity/Energy)
- Same items: Raw/Cooked Fish, Salt/Purified Water, Canned Food, Medicine, Knife, Fishing Rod, Spear, etc.
- Same events: Shark circling, Night storms, Debris fields, Seagulls, Rain, Ship sightings
- Same crafting: Purified water, Cooked fish, Fish soup, Rope, Fishing rod, Spear, Water catcher, Signal fire, Repair kit, Medicine, Shark repellent
- Same win conditions: Rescue, Escape, True Ending

### 2D Adaptations
- Side-view raft with animated ocean
- Pixel art generated programmatically (no external assets needed)
- Day/night visual transitions with gradients
- Particle effects for water, healing, crafting
- Screen shake on damage
- Floating text feedback

### Technical Highlights
- **No external assets** - All sprites generated at runtime
- **Pure Python + pygame** - Easy to modify and extend
- **Save/Load system** - JSON-based, multiple slots
- **Modular architecture** - Easy to add items, events, recipes
- **Cross-platform** - Runs on Windows, Linux, macOS

## Development

### Adding New Items
Edit `src/config.py` - add to `ITEMS` dictionary with:
- name, type, icon, stack size
- stat effects (hunger, thirst, health, sanity)
- description, rarity

### Adding New Events
Edit `src/config.py` - add to `EVENTS` dictionary with:
- name, type (day/night/special), text, weight
- choices with effects and requirements

### Adding Crafting Recipes
Edit `src/config.py` - add to `CRAFTING_RECIPES` with:
- ingredients, time_cost, energy_cost, description

## Troubleshooting

### Game won't start
- Ensure pygame is installed: `pip install pygame`
- Check Python version: `python --version` (3.8+ required)
- Run from `src/` directory

### Build fails
- Install pyinstaller: `pip install pyinstaller`
- On Linux, install development headers: `sudo apt install python3-dev`
- Clean build folder and retry

### Performance issues
- Reduce particle count in `render.py`
- Lower FPS in `config.py`
- Disable screen shake in settings

## Credits

Original game concept: "Don't Sleep With The Fishes" (3D indie survival game)
2D Pixel Remake: Built with Python + pygame
All pixel art generated programmatically at runtime

## License

This is a fan-made tribute/remake for educational purposes.
Original game IP belongs to its creators.

---

**Survive the ocean. Don't sleep with the fishes.**