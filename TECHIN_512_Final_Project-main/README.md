# TECHIN512 Final Project
## Introduction
A retro-style platformer game built with CircuitPython for embedded systems, featuring motion controls, LED effects, and progressive difficulty levels.

## Table of Contents
- [Overview](#overview)
- [How the Game Works](#how-the-game-works)
- [Hardware Components](#hardware-components)
- [Game Features](#game-features)
- [Installation](#installation)
- [Controls](#controls)
- [Difficulty Levels](#difficulty-levels)
- [Enclosure Design](#enclosure-design)
- [System Diagram](#system-diagram)
- [Circuit Diagram](#circuit-diagram)
- [Libraries Used](#libraries-used)

---

## Overview

**Pixel Cat** is an embedded gaming system that combines retro pixel art aesthetics with modern motion sensing technology. Players control a cute pixel cat that must collect fish while avoiding bombs and obstacles across 10 increasingly challenging levels.

The game features:
- **Motion-based controls** using an ADXL345 accelerometer
- **Visual** through a 128x64 OLED display
- **Lighting effects** with a LED NeoPixel strip
- **Audio feedback** via a buzzer
- **Three difficulty modes**: Easy, Medium, and Hard

## How the Game Works

### Game Objective
Control the pixel cat to collect the target number of fish within the time limit for each level. Complete all 10 levels to win the game!

### Game Mechanics

#### Movement System
- **Horizontal Movement**: Tilt the device left or right (controlled by ADXL345 accelerometer)
  - Tilt angle is converted to horizontal velocity
  - Dead zone prevents unintentional drift
  - Movement speed adjustable per difficulty

- **Jumping**: Press the jump button (D6)
  - Physics-based jumping with gravity
  - Can only jump when on the ground
  - Used to collect fish and avoid ground obstacles

#### Collectibles & Obstacles
1. **Fish** 
   - Primary collectible
   - Must be collected with the cat's basket
   - Counts toward level completion target
   - Falls from the top of the screen

2. **Bombs** 
   - Hazardous obstacles
   - Any collision results in game over
   - Fall speed increases with level progression
   - Spawn rate increases with difficulty

3. **Stones**  (Medium/Hard only)
   - Ground-based obstacles
   - Appear temporarily (1 second lifetime)
   - Only dangerous when cat is on the ground
   - Require timing and jumping to avoid

#### Level Progression
- **10 Total Levels** with increasing difficulty
- Each level requires more fish and less time
- Falling speed increases each level
- Enemy spawn rates escalate progressively

#### Scoring System
- +1 point per fish collected
- Score carries over between levels
- Final score displayed on **Game Over Screen**


## Hardware Components

### Core Components

| Component | Model | Pin Connection | Purpose |
|-----------|-------|----------------|---------|
| **Microcontroller** | Compatible with CircuitPython | - | Main processor |
| **OLED Display** | SSD1306 (128x64) | I2C: D4 (SDA), D5 (SCL) | Game visuals |
| **Accelerometer** | ADXL345 | I2C: D4 (SDA), D5 (SCL) | Motion sensing |
| **LED Strip** | NeoPixel | D9 | Ambient effects |
| **Buzzer** | Piezo Buzzer | D7 | Audio feedback |
| **Jump Button** | Tactile Push Button | D6 | Jump/Confirm |
| **Rotary Encoder** | KY-040 | D2 (CLK), D3 (DT) | Menu navigation |

### Additional Hardware Features

#### LED Strip Effects
- **Opening Animation**: Rainbow gradient during startup
- **Menu Screen**: White wave pattern
- **Success**: All green flash
- **Failure**: All red flash
- **Game Over**: Persistent status indication

#### Buzzer Sound Effects
- **Success Sound**: Long beep (0.4s)
- **Failure Sound**: Pattern beep (short-short-short)
- **Collision Detection**: Immediate feedback

#### Accelerometer Configuration
- **Range**: ±2G for sensitive control
- **Dead Zone**: 1.0 (prevents drift)
- **Sensitivity**: Adjustable per difficulty
  - Easy: 20 (less sensitive)
  - Medium: 18
  - Hard: 15 (more sensitive)

---

## Game Features

### Visual Design
- **Retro Pixel Art**: 16x16 pixel sprite for cat character
- **Smooth Animations**: 60+ FPS rendering
- **HUD Display**: Real-time level, time, and progress tracking
- **Opening Animation**: Polished startup sequence

### Progressive Difficulty

#### Easy Mode
- 60 seconds base time
- 2 fish starting target
- No stone obstacles
- Slower bomb spawn rate
- Forgiving movement controls

#### Medium Mode
- 35 seconds base time
- 4 fish starting target
- Stone obstacles after 10 seconds
- Moderate bomb spawn rate
- Balanced controls

#### Hard Mode
- 30 seconds base time
- 5 fish starting target
- Stone obstacles after 5 seconds
- Aggressive bomb spawn rate
- Precise movement controls

### Level Scaling System
Each subsequent level increases:
- Fish target by +1
- Time limit decreases by -2 seconds (minimum 15s)
- Fall speed by +0.3
- Bomb spawn rate by +20%
- Fish spawn rate by +0.002

---

## Installation

### Prerequisites
- CircuitPython 8.0+ installed on your microcontroller
- All hardware components connected per circuit diagram

### Setup Steps

1. **Clone the Repository**
   ```bash
   git clone https://github.com/liziying115-dev/TECHIN_512_Final_Project.git
   ```

2. **Install Libraries**
   Copy all libraries from the `lib/` folder to your device's `lib/` folder:
   ```
   lib/
   ├── adafruit_displayio_ssd1306.mpy
   ├── adafruit_display_text/
   ├── adafruit_adxl34x.mpy
   ├── neopixel.mpy
   ```

3. **Upload Code**
   Copy `code.py` to the root of your CircuitPython device

4. **Wire Hardware**
   Follow the circuit diagram (see `circuit_diagram.png`)

5. **Power On**
   The game will start automatically with the opening animation

---

## Controls

### Menu Navigation
- **Rotary Encoder**: Rotate to select difficulty (Easy/Medium/Hard)
- **Jump Button (D6)**: Confirm selection

### In-Game Controls
- **Tilt Left/Right**: Move cat horizontally
- **Jump Button (D6)**: Jump over obstacles and collect fish
- **Hold Steady**: Cat remains stationary

### Tips
- Collect fish by touching them with the cat's basket
- Time your jumps to avoid ground stones
- Watch the timer and fish counter in the HUD
- Use LED feedback to gauge game state

---

## Difficulty Levels

| Parameter | Easy | Medium | Hard |
|-----------|------|--------|------|
| Base Time | 40s | 35s | 30s |
| Starting Fish | 3 | 4 | 5 |
| Stone Obstacles | ❌ | ✅ (10s delay) | ✅ (5s delay) |
| Bomb Spawn Rate | 0.003 | 0.006 | 0.008 |
| Move Speed | 12.0 | 14.0 | 16.0 |
| Accel Sensitivity | 20 | 18 | 15 |

---

## Enclosure Design

### Design Philosophy
The enclosure design prioritizes **functionality**, **ergonomics**, and **visual appeal** while maintaining the retro gaming aesthetic.

### Key Design Considerations

#### 1. **Screen Visibility**
- OLED display positioned at eye level
- Anti-glare matte finish option
- Recessed screen protection bezel

#### 2. **Ergonomic Control Placement**
- **Jump Button**: Right thumb position (for right-handed users)
- **Rotary Encoder**: Left side for menu navigation
- **Device Tilt**: Natural grip encourages intuitive tilting

#### 3. **LED Strip Integration**
- Creates ambient glow without direct LED glare
- Visible from front
- Enhances retro arcade aesthetic

#### 4. **Material Selection**
- **Material**: Laser-cut draftboard
- **Finish**: Matte brown
- **Buttons**: Tactile arcade-style buttons


### Enclosure

See `Enclousre_Blueprint.png` in Documentation for the Structure.

## System Diagram

See `system_diagram.png` for in Documentation the complete system architecture.

### System Flow
```
┌──────────────┐
│   Power On   │
└──────┬───────┘
       │
       ▼
┌──────────────────┐
│ Opening Animation│
│  (LED Rainbow)   │
└──────┬───────────┘
       │
       ▼
┌──────────────────┐
│  Start Screen    │
│ (Cat Animation)  │
└──────┬───────────┘
       │
       ▼
┌──────────────────┐
│ Difficulty Menu  │
│ (Encoder Select) │
└──────┬───────────┘
       │
       ▼
┌──────────────────┐
│  Level Loop      │
│  (1-10)          │
└──────┬───────────┘
       │
       ├─► Success ──► Win Screen ──► Best Score ──► Return to Start Screen
       │
       └─► Failure ──► Game Over Screen
                          │
                          └─► Return to Start Screen
```


## Circuit Diagram

See `circuit_diagram.png` for the complete wiring schematic.

### Connection Summary

#### I2C Bus (Shared)
- **SDA**: D4
- **SCL**: D5
- **Devices**: OLED Display (0x3C), ADXL345 (0x53)

#### Digital Pins
- **D6**: Jump Button (Pull-up)
- **D7**: Buzzer (Output)
- **D9**: NeoPixel LED Strip (Data)

#### Rotary Encoder
- **D2**: CLK (Encoder A)
- **D3**: DT (Encoder B)

## Libraries Used

### Required CircuitPython Libraries

| Library | Version | Purpose |
|---------|---------|---------|
| `adafruit_displayio_ssd1306` | Latest | OLED display driver |
| `adafruit_display_text` | Latest | Text rendering |
| `adafruit_adxl34x` | Latest | Accelerometer driver |
| `neopixel` | Latest | LED strip control |
| `displayio` | Built-in | Display management |
| `busio` | Built-in | I2C communication |
| `digitalio` | Built-in | GPIO control |
| `board` | Built-in | Pin definitions |
| `time` | Built-in | Timing functions |
| `random` | Built-in | Randomization |

### Library Installation

Download the CircuitPython library bundle from:
https://circuitpython.org/libraries

Extract and copy the required libraries to your device's `lib/` folder.


**Enjoy playing Pixel Cat! 🐱🐟💣🪨**