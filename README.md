# Soul Battle Creator

A comprehensive bullet-hell fight creation engine inspired by Undertale.

## Features

- **Modular Architecture**: Easy to extend and add new attack types.
- **Fight Editor**: Allows placing attacks, testing them, and adjusting properties.
- **Battle Engine**: Red and Blue soul modes, physics, collision detection.
- **JSON Save/Load**: Save your fights and load them later.

## Running the Application

1. Make sure you have python installed.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the application:
   ```bash
   python main.py
   ```

## Controls

### Battle
- **Arrow Keys / WASD**: Move the soul.
- **Up / W (Blue Soul)**: Jump.

### Editor
- **Click**: Select UI elements or buttons.
- **ESC**: Return to main menu.

## Architecture

- `main.py`: Entry point, manages game states and main menu.
- `editor/`: Contains the editor UI, timeline, properties panel.
- `battle/`: Contains the core gameplay loop, soul logic, physics.
- `attacks/`: Contains all attack types (Bone, GasterBlaster, GravityChange).
- `saves/`: Directory for JSON files containing fight data.
- `assets/`: Directory for graphics and sounds.

-## Tips
blue attacks: dont move. white attacks: dont touch it at all. orange attacks: move while touching it. red hearts: move freely. blue heart: gravity up, left down or right.
