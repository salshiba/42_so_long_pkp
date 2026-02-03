# So Long (Python Edition)

A top-down 2D puzzle game built from scratch using Python and the Arcade library. This project is an implementation of the 42 retired "so_long" assignment for 42 Penang Pre-Kick Off.

![Game Screenshot](assets/screenshot.png) 

## 🎮 Game Description
The player controls a pixel character who must collect all coins, avoid enemies (patrol), and reach the exit. The game engine parses a 2D map file that validates the pathing logic.

## ✨ Key Features
*   **Custom Game Engine:** Built using the `arcade` library.
*   **Map Parsing:** Parses `.ber` text files into 2D tile grids.
*   **Path Validation:** Uses **Flood Fill Algorithm** to check the map is solvable before loading.
*   **Dynamic Animation:** State-based animation system for coins.
*   **Reactive Audio:** Background music management and sound effects.

## 🛠️ Technical Stack
*   **Language:** Python 3.11+
*   **Library:** Arcade
*   **Package Manager:** uv

### Prerequisites
*   Python 3.10 or higher

## 🕹️ Controls
*   **Up Arrow**: Move Up
*   **Down Arrow**: Move Down
*   **Left Arrow**: Move Left
*   **Right Arrow**: Move Right
*   **ESC**: Reset Level


## 📂 Assets Credits
*   **Art:** [Kenny Assets](https://kenney.nl/) (1-bit Pack)
*   **Sound:** Arcade Standard Resources
