# Pac-Man Game with A* Pathfinding AI - Enhanced Edition

A classic Pac-Man game implementation featuring intelligent ghost AI using the A* pathfinding algorithm, with enhanced graphics, animations, unique ghost personalities, and gameplay features.

## ✨ Enhanced Features

### Visual Enhancements
- **Animated Pac-Man**: Realistic mouth opening/closing animation synchronized with movement
- **Detailed Ghost Graphics**: Animated eyes that track movement direction, wavy body design
- **Smooth Movement**: 60 FPS interpolated motion for fluid gameplay
- **Enhanced UI**: High score tracking, ghost personality indicators, visual effects

### AI & Gameplay
- **4 Unique Ghost Personalities** using A* pathfinding:
  - **Blinky (Red)**: Aggressive chaser - directly pursues Pac-Man
  - **Pinky (Pink)**: Ambusher - targets 4 tiles ahead of Pac-Man's direction
  - **Inky (Cyan)**: Flanker - uses complex positioning relative to Pac-Man and Blinky
  - **Clyde (Orange)**: Shy - chases when far, retreats when close
  
- **Bonus Fruit System**: Randomly appearing fruits (Cherry, Strawberry, Orange, Apple) worth 100-500 points
- **Power Pellets**: Turn ghosts blue and vulnerable for a limited time
- **Persistent High Score**: Automatically saved and loaded between sessions
- **Sound Effects**: Chomp, ghost eating, death sounds (programmatically generated)

## Features

- **Classic Pac-Man Gameplay**: Navigate the maze, collect pellets, and avoid ghosts
- **A* Pathfinding AI**: Ghosts use the A* algorithm to intelligently navigate through the maze
- **Score System**: Earn points for eating pellets, power pellets, frightened ghosts, and bonus fruits
- **Lives System**: Three lives to complete the game
- **Win Condition**: Collect all pellets to win

## Installation

1. Install the required dependencies:
```bash
pip install -r requirements.txt
```

Or install pygame directly:
```bash
pip install pygame
```

## How to Play

1. Run the game:
```bash
python pacman_game.py
```

2. Controls:
   - **Arrow Keys**: Move Pac-Man (Up, Down, Left, Right)
   - **Space**: Restart game (when game over or won)

3. Gameplay:
   - Collect all the pellets (white dots) to win
   - Each ghost has a unique AI personality - learn their patterns!
   - Eat power pellets (big white dots) to frighten ghosts temporarily
   - Eat frightened ghosts (they turn blue) for bonus points (200 pts)
   - Grab bonus fruits when they appear for big points (100-500 pts)
   - Watch out for the different ghost behaviors!
   - You have 3 lives
   - Try to beat your high score!

## AI Implementation

### A* Pathfinding Algorithm

The ghosts use the A* pathfinding algorithm to find the shortest path to their targets. This makes them challenging opponents that actively hunt you through the maze with intelligent navigation.

**How it works:**
- Each ghost calculates the optimal path to their target position
- Uses Manhattan distance as a heuristic function
- Navigates around walls and obstacles efficiently
- Updates path periodically for performance optimization
- Each ghost has a unique personality that determines its target

### Ghost Personalities

**Blinky (Red) - "The Chaser"**
- Direct and aggressive pursuit
- Always targets Pac-Man's current position
- Most dangerous in open spaces

**Pinky (Pink) - "The Ambusher"**
- Strategic targeting
- Aims 4 tiles ahead of Pac-Man's direction
- Tries to cut you off before you get there

**Inky (Cyan) - "The Flanker"**
- Complex behavior using Blinky's position
- Creates flanking maneuvers
- Unpredictable and tactical

**Clyde (Orange) - "The Shy One"**
- Dual personality behavior
- Chases when far away (>8 tiles)
- Retreats to corner when close
- Creates interesting chase dynamics

### Ghost Behavior
- **Normal Mode**: Each ghost chases using A* pathfinding with unique targeting strategies
- **Frightened Mode**: When Pac-Man eats a power pellet, ghosts turn blue, slow down, and flee

## Code Structure

- **PacMan Class**: Handles player movement, input, and smooth animation
- **Ghost Class**: Implements A* pathfinding with unique personality-based targeting
- **Fruit Class**: Manages bonus fruit spawning and collection
- **SoundManager Class**: Handles programmatic sound effect generation
- **Game Class**: Manages game state, collision detection, high scores, and rendering
- **MAZE**: 2D array defining the level layout

## Scoring

- Small pellet: 10 points
- Power pellet: 50 points
- Frightened ghost: 200 points
- Cherry fruit: 100 points
- Strawberry fruit: 200 points
- Orange fruit: 300 points
- Apple fruit: 500 points

## Technical Highlights

- **Smooth 60 FPS Animation**: Interpolated movement for fluid gameplay
- **Performance Optimized**: Path updates at intervals rather than every frame
- **Persistent Storage**: High scores saved to `highscore.json`
- **Programmatic Sound**: Generated audio without external files
- **Advanced AI**: Each ghost uses unique targeting strategies with A* pathfinding

## Future Enhancements

Possible improvements to consider:
- Multiple levels with increasing difficulty
- Ghost scatter/chase mode timing
- Machine Learning alternative (Deep Q-Learning for Pac-Man AI)
- Sprite-based graphics
- Background music
- Maze editor

## Requirements

- Python 3.7+
- Pygame 2.x

Enjoy the game!
