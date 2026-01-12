import pygame
import sys
import heapq
import random
import math
import json
import os
from enum import Enum
from typing import List, Tuple, Set, Optional

# Initialize Pygame
pygame.init()
pygame.mixer.init()

# Constants
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
CELL_SIZE = 30
MAZE_WIDTH = 25
MAZE_HEIGHT = 19

# Colors
BLACK = (0, 0, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
PINK = (255, 184, 255)
CYAN = (0, 255, 255)
ORANGE = (255, 165, 0)
DARK_BLUE = (0, 0, 139)
GREEN = (0, 255, 0)

# FPS
FPS = 60  # Increased for smooth animation
MOVE_SPEED = 0.1  # Grid cells per frame for smooth movement

class Direction(Enum):
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)
    NONE = (0, 0)

class SoundManager:
    """Manages game sounds with fallback if audio files don't exist"""
    def __init__(self):
        self.sounds = {}
        self.enabled = True
        
    def create_beep(self, frequency: int, duration: int):
        """Create a simple beep sound programmatically"""
        try:
            import numpy as np
            sample_rate = 22050
            n_samples = int(round(duration * sample_rate / 1000))
            
            # Generate sine wave
            t = np.linspace(0, duration / 1000, n_samples)
            wave = np.sin(2 * np.pi * frequency * t)
            
            # Convert to 16-bit audio
            audio = (wave * 32767 * 0.3).astype(np.int16)
            
            # Convert to stereo
            stereo = np.zeros((n_samples, 2), dtype=np.int16)
            stereo[:, 0] = audio
            stereo[:, 1] = audio
            
            sound = pygame.sndarray.make_sound(stereo)
            return sound
        except:
            return None
    
    def load_sounds(self):
        """Load or create sound effects"""
        try:
            # Create simple sound effects programmatically
            self.sounds['chomp'] = self.create_beep(400, 50)
            self.sounds['eat_ghost'] = self.create_beep(600, 100)
            self.sounds['death'] = self.create_beep(200, 300)
            self.sounds['fruit'] = self.create_beep(800, 100)
        except:
            self.enabled = False
    
    def play(self, sound_name: str):
        """Play a sound effect"""
        if self.enabled and sound_name in self.sounds and self.sounds[sound_name]:
            try:
                self.sounds[sound_name].play()
            except:
                pass

# Maze layout (1 = wall, 0 = path, 2 = pellet, 3 = power pellet)
MAZE = [
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    [1,2,2,2,2,2,2,2,2,2,2,1,2,2,2,2,2,2,2,2,2,2,2,2,1],
    [1,2,1,1,1,2,1,1,1,1,2,1,2,1,1,1,1,2,1,1,1,2,1,2,1],
    [1,3,1,1,1,2,1,1,1,1,2,1,2,1,1,1,1,2,1,1,1,2,1,3,1],
    [1,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,1],
    [1,2,1,1,1,2,1,2,1,1,1,1,1,1,1,2,1,2,1,1,1,2,1,2,1],
    [1,2,2,2,2,2,1,2,2,2,2,1,2,2,2,2,1,2,2,2,2,2,2,2,1],
    [1,1,1,1,1,2,1,1,1,1,0,1,0,1,1,1,1,2,1,1,1,1,1,1,1],
    [1,1,1,1,1,2,1,0,0,0,0,0,0,0,0,0,1,2,1,1,1,1,1,1,1],
    [1,1,1,1,1,2,1,0,1,1,0,0,0,1,1,0,1,2,1,1,1,1,1,1,1],
    [0,0,0,0,0,2,0,0,1,0,0,0,0,0,1,0,0,2,0,0,0,0,0,0,0],
    [1,1,1,1,1,2,1,0,1,1,1,1,1,1,1,0,1,2,1,1,1,1,1,1,1],
    [1,1,1,1,1,2,1,0,0,0,0,0,0,0,0,0,1,2,1,1,1,1,1,1,1],
    [1,1,1,1,1,2,1,0,1,1,1,1,1,1,1,0,1,2,1,1,1,1,1,1,1],
    [1,2,2,2,2,2,2,2,2,2,2,1,2,2,2,2,2,2,2,2,2,2,2,2,1],
    [1,2,1,1,1,2,1,1,1,1,2,1,2,1,1,1,1,2,1,1,1,2,1,2,1],
    [1,2,2,2,1,2,2,2,2,2,2,2,2,2,2,2,2,2,1,2,2,2,2,2,1],
    [1,1,1,2,1,2,1,2,1,1,1,1,1,1,1,2,1,2,1,2,1,1,1,1,1],
    [1,2,2,2,2,2,1,2,2,2,2,1,2,2,2,2,1,2,2,2,2,2,2,2,1],
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
]

class Fruit:
    """Bonus fruit that appears randomly"""
    def __init__(self):
        self.x = 0
        self.y = 0
        self.active = False
        self.timer = 0
        self.types = [
            ("Cherry", RED, 100),
            ("Strawberry", PINK, 200),
            ("Orange", ORANGE, 300),
            ("Apple", GREEN, 500)
        ]
        self.current_type = 0
        
    def spawn(self, maze: List[List[int]]):
        """Spawn fruit at a random empty location"""
        empty_cells = []
        for y in range(MAZE_HEIGHT):
            for x in range(MAZE_WIDTH):
                if maze[y][x] in [0, 2]:
                    empty_cells.append((x, y))
        
        if empty_cells:
            self.x, self.y = random.choice(empty_cells)
            self.current_type = random.randint(0, len(self.types) - 1)
            self.active = True
            self.timer = 300  # 5 seconds at 60 FPS
    
    def update(self):
        """Update fruit timer"""
        if self.active:
            self.timer -= 1
            if self.timer <= 0:
                self.active = False
    
    def draw(self, screen: pygame.Surface):
        """Draw the fruit"""
        if self.active:
            center_x = self.x * CELL_SIZE + CELL_SIZE // 2
            center_y = self.y * CELL_SIZE + CELL_SIZE // 2
            color = self.types[self.current_type][1]
            pygame.draw.circle(screen, color, (center_x, center_y), CELL_SIZE // 3)
            pygame.draw.circle(screen, WHITE, (center_x, center_y), CELL_SIZE // 3, 2)
    
    def get_score(self) -> int:
        """Get the score value of current fruit"""
        return self.types[self.current_type][2]

class PacMan:
    def __init__(self, x: int, y: int):
        self.grid_x = x
        self.grid_y = y
        self.x = float(x)  # Smooth position
        self.y = float(y)
        self.direction = Direction.NONE
        self.next_direction = Direction.NONE
        self.speed = MOVE_SPEED
        self.mouth_angle = 0
        self.mouth_opening = True
        self.animation_speed = 5
        
    def update(self, maze: List[List[int]]):
        # Animate mouth
        if self.mouth_opening:
            self.mouth_angle += self.animation_speed
            if self.mouth_angle >= 45:
                self.mouth_opening = False
        else:
            self.mouth_angle -= self.animation_speed
            if self.mouth_angle <= 0:
                self.mouth_opening = True
        
        # Try to change direction if requested
        if self.next_direction != Direction.NONE:
            next_x = int(self.x + self.next_direction.value[0])
            next_y = int(self.y + self.next_direction.value[1])
            # Only change direction at grid positions
            if abs(self.x - round(self.x)) < 0.1 and abs(self.y - round(self.y)) < 0.1:
                if self.is_valid_move(next_x, next_y, maze):
                    self.direction = self.next_direction
                    self.x = round(self.x)
                    self.y = round(self.y)
        
        # Move in current direction with smooth interpolation
        if self.direction != Direction.NONE:
            next_x = self.x + self.direction.value[0] * self.speed
            next_y = self.y + self.direction.value[1] * self.speed
            
            # Check if we can continue moving
            target_grid_x = int(next_x + self.direction.value[0] * 0.5)
            target_grid_y = int(next_y + self.direction.value[1] * 0.5)
            
            if self.is_valid_move(target_grid_x, target_grid_y, maze):
                self.x = next_x
                self.y = next_y
            else:
                # Snap to grid when hitting wall
                self.x = round(self.x)
                self.y = round(self.y)
        
        # Update grid position
        self.grid_x = int(round(self.x))
        self.grid_y = int(round(self.y))
        
        # Wrap around edges
        if self.grid_x < 0:
            self.grid_x = MAZE_WIDTH - 1
            self.x = float(self.grid_x)
        elif self.grid_x >= MAZE_WIDTH:
            self.grid_x = 0
            self.x = 0.0
    
    def is_valid_move(self, x: int, y: int, maze: List[List[int]]) -> bool:
        if 0 <= x < MAZE_WIDTH and 0 <= y < MAZE_HEIGHT:
            return maze[y][x] != 1
        return True  # Allow wrapping
    
    def draw(self, screen: pygame.Surface):
        center_x = int(self.x * CELL_SIZE + CELL_SIZE // 2)
        center_y = int(self.y * CELL_SIZE + CELL_SIZE // 2)
        radius = CELL_SIZE // 2 - 2
        
        # Determine mouth direction based on movement
        angle_offset = 0
        if self.direction == Direction.RIGHT:
            angle_offset = 0
        elif self.direction == Direction.LEFT:
            angle_offset = 180
        elif self.direction == Direction.UP:
            angle_offset = 90
        elif self.direction == Direction.DOWN:
            angle_offset = 270
        
        # Draw Pac-Man with animated mouth
        if self.direction != Direction.NONE:
            start_angle = math.radians(angle_offset + self.mouth_angle)
            end_angle = math.radians(angle_offset + 360 - self.mouth_angle)
            
            # Draw filled circle with mouth
            points = [(center_x, center_y)]
            for angle in range(int(math.degrees(start_angle)), int(math.degrees(end_angle)) + 1, 5):
                x = center_x + radius * math.cos(math.radians(angle))
                y = center_y - radius * math.sin(math.radians(angle))
                points.append((int(x), int(y)))
            points.append((center_x, center_y))
            
            if len(points) > 2:
                pygame.draw.polygon(screen, YELLOW, points)
        else:
            pygame.draw.circle(screen, YELLOW, (center_x, center_y), radius)

class Ghost:
    def __init__(self, x: int, y: int, color: Tuple[int, int, int], name: str, personality: str):
        self.grid_x = x
        self.grid_y = y
        self.x = float(x)
        self.y = float(y)
        self.start_x = x
        self.start_y = y
        self.color = color
        self.name = name
        self.personality = personality  # "aggressive", "ambush", "patrol", "shy"
        self.frightened = False
        self.frightened_timer = 0
        self.speed = MOVE_SPEED * 0.85  # Slightly slower than Pac-Man
        self.target_x = x
        self.target_y = y
        self.path = []
        self.path_update_timer = 0
        
    def update(self, pacman: PacMan, maze: List[List[int]], other_ghosts: List['Ghost']):
        if self.frightened:
            self.frightened_timer -= 1
            if self.frightened_timer <= 0:
                self.frightened = False
        
        # Update path periodically (not every frame for performance)
        self.path_update_timer -= 1
        if self.path_update_timer <= 0:
            self.path_update_timer = 10  # Update every 10 frames
            target = self.get_target(pacman, other_ghosts)
            self.path = self.a_star_pathfinding((self.grid_x, self.grid_y), target, maze)
        
        # Move towards next position in path
        if len(self.path) > 1:
            next_pos = self.path[1]
            target_x, target_y = next_pos
            
            # Smooth movement towards target
            dx = target_x - self.x
            dy = target_y - self.y
            dist = math.sqrt(dx*dx + dy*dy)
            
            if dist > 0.1:
                move_x = (dx / dist) * self.speed
                move_y = (dy / dist) * self.speed
                self.x += move_x
                self.y += move_y
            else:
                self.x = target_x
                self.y = target_y
                self.path.pop(0)  # Reached waypoint, remove it
        
        # Update grid position
        self.grid_x = int(round(self.x))
        self.grid_y = int(round(self.y))
    
    def get_target(self, pacman: PacMan, other_ghosts: List['Ghost']) -> Tuple[int, int]:
        """Get target position based on ghost personality"""
        if self.frightened:
            # Run away from Pac-Man
            dx = self.grid_x - pacman.grid_x
            dy = self.grid_y - pacman.grid_y
            return (self.grid_x + dx, self.grid_y + dy)
        
        if self.personality == "aggressive":
            # Blinky: Direct chase
            return (pacman.grid_x, pacman.grid_y)
        
        elif self.personality == "ambush":
            # Pinky: Target 4 tiles ahead of Pac-Man
            offset = 4
            target_x = pacman.grid_x + pacman.direction.value[0] * offset
            target_y = pacman.grid_y + pacman.direction.value[1] * offset
            return (target_x, target_y)
        
        elif self.personality == "patrol":
            # Inky: Complex targeting using Blinky's position
            blinky = other_ghosts[0] if other_ghosts else self
            offset = 2
            intermediate_x = pacman.grid_x + pacman.direction.value[0] * offset
            intermediate_y = pacman.grid_y + pacman.direction.value[1] * offset
            target_x = intermediate_x + (intermediate_x - blinky.grid_x)
            target_y = intermediate_y + (intermediate_y - blinky.grid_y)
            return (target_x, target_y)
        
        else:  # "shy" - Clyde
            # Chase if far away, run to corner if close
            dist = abs(self.grid_x - pacman.grid_x) + abs(self.grid_y - pacman.grid_y)
            if dist > 8:
                return (pacman.grid_x, pacman.grid_y)
            else:
                return (0, MAZE_HEIGHT - 1)  # Bottom left corner
    
    def a_star_pathfinding(self, start: Tuple[int, int], goal: Tuple[int, int], 
                          maze: List[List[int]]) -> List[Tuple[int, int]]:
        """A* pathfinding algorithm to find shortest path to target"""
        def heuristic(a: Tuple[int, int], b: Tuple[int, int]) -> float:
            return abs(a[0] - b[0]) + abs(a[1] - b[1])
        
        def get_neighbors(pos: Tuple[int, int]) -> List[Tuple[int, int]]:
            x, y = pos
            neighbors = []
            for dx, dy in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
                nx, ny = x + dx, y + dy
                if 0 <= nx < MAZE_WIDTH and 0 <= ny < MAZE_HEIGHT:
                    if maze[ny][nx] != 1:
                        neighbors.append((nx, ny))
            return neighbors
        
        # Clamp goal to valid maze bounds
        goal = (max(0, min(goal[0], MAZE_WIDTH - 1)), 
                max(0, min(goal[1], MAZE_HEIGHT - 1)))
        
        counter = 0
        open_set = [(0, counter, start)]
        came_from = {}
        g_score = {start: 0}
        f_score = {start: heuristic(start, goal)}
        open_set_hash = {start}
        
        max_iterations = 200  # Limit iterations for performance
        iterations = 0
        
        while open_set and iterations < max_iterations:
            iterations += 1
            current = heapq.heappop(open_set)[2]
            open_set_hash.remove(current)
            
            if current == goal:
                path = [current]
                while current in came_from:
                    current = came_from[current]
                    path.append(current)
                return path[::-1]
            
            for neighbor in get_neighbors(current):
                tentative_g_score = g_score[current] + 1
                
                if neighbor not in g_score or tentative_g_score < g_score[neighbor]:
                    came_from[neighbor] = current
                    g_score[neighbor] = tentative_g_score
                    f_score[neighbor] = tentative_g_score + heuristic(neighbor, goal)
                    
                    if neighbor not in open_set_hash:
                        counter += 1
                        heapq.heappush(open_set, (f_score[neighbor], counter, neighbor))
                        open_set_hash.add(neighbor)
        
        return [start]
    
    def reset(self):
        self.grid_x = self.start_x
        self.grid_y = self.start_y
        self.x = float(self.start_x)
        self.y = float(self.start_y)
        self.frightened = False
        self.frightened_timer = 0
        self.path = []
    
    def draw(self, screen: pygame.Surface):
        center_x = int(self.x * CELL_SIZE + CELL_SIZE // 2)
        center_y = int(self.y * CELL_SIZE + CELL_SIZE // 2)
        radius = CELL_SIZE // 2 - 2
        
        # Body color
        color = DARK_BLUE if self.frightened else self.color
        
        # Draw ghost body (circle top, wavy bottom)
        pygame.draw.circle(screen, color, (center_x, center_y - 2), radius)
        pygame.draw.rect(screen, color, (center_x - radius, center_y - 2, radius * 2, radius))
        
        # Draw wavy bottom
        wave_points = []
        for i in range(5):
            x = center_x - radius + (radius * 2 // 4) * i
            y = center_y + radius - 2 if i % 2 == 0 else center_y + radius + 2
            wave_points.append((x, y))
        wave_points.append((center_x + radius, center_y))
        wave_points.append((center_x - radius, center_y))
        pygame.draw.polygon(screen, color, wave_points)
        
        # Draw eyes
        if not self.frightened:
            eye_offset = 4
            eye_radius = 3
            pupil_radius = 2
            
            # Determine pupil direction based on movement
            look_x, look_y = 0, 0
            if abs(self.x - self.grid_x) > 0.1 or abs(self.y - self.grid_y) > 0.1:
                look_x = 1 if self.x > self.grid_x else (-1 if self.x < self.grid_x else 0)
                look_y = 1 if self.y > self.grid_y else (-1 if self.y < self.grid_y else 0)
            
            # Left eye
            pygame.draw.circle(screen, WHITE, (center_x - eye_offset, center_y - 4), eye_radius)
            pygame.draw.circle(screen, BLACK, (center_x - eye_offset + look_x, center_y - 4 + look_y), pupil_radius)
            
            # Right eye
            pygame.draw.circle(screen, WHITE, (center_x + eye_offset, center_y - 4), eye_radius)
            pygame.draw.circle(screen, BLACK, (center_x + eye_offset + look_x, center_y - 4 + look_y), pupil_radius)
        else:
            # Frightened face
            mouth_y = center_y + 2
            pygame.draw.line(screen, WHITE, (center_x - 6, mouth_y), (center_x + 6, mouth_y), 2)

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Pac-Man with A* Pathfinding AI - Enhanced Edition")
        self.clock = pygame.time.Clock()
        self.maze = [row[:] for row in MAZE]
        self.score = 0
        self.high_score = self.load_high_score()
        self.lives = 3
        self.game_over = False
        self.won = False
        
        # Sound manager
        self.sound_manager = SoundManager()
        self.sound_manager.load_sounds()
        
        # Initialize Pacman
        self.pacman = PacMan(12, 15)
        
        # Initialize Ghosts with unique personalities
        self.ghosts = [
            Ghost(11, 9, RED, "Blinky", "aggressive"),
            Ghost(12, 9, PINK, "Pinky", "ambush"),
            Ghost(13, 9, CYAN, "Inky", "patrol"),
            Ghost(12, 10, ORANGE, "Clyde", "shy")
        ]
        
        # Fruit system
        self.fruit = Fruit()
        self.fruit_spawn_timer = 600  # Spawn fruit every 10 seconds
        
        self.total_pellets = sum(row.count(2) for row in self.maze) + \
                            sum(row.count(3) for row in self.maze)
        self.pellets_eaten = 0
        self.chomp_timer = 0
        
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
    
    def load_high_score(self) -> int:
        """Load high score from file"""
        try:
            if os.path.exists('highscore.json'):
                with open('highscore.json', 'r') as f:
                    data = json.load(f)
                    return data.get('high_score', 0)
        except:
            pass
        return 0
    
    def save_high_score(self):
        """Save high score to file"""
        try:
            with open('highscore.json', 'w') as f:
                json.dump({'high_score': self.high_score}, f)
        except:
            pass
    
    def handle_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    self.pacman.next_direction = Direction.UP
                elif event.key == pygame.K_DOWN:
                    self.pacman.next_direction = Direction.DOWN
                elif event.key == pygame.K_LEFT:
                    self.pacman.next_direction = Direction.LEFT
                elif event.key == pygame.K_RIGHT:
                    self.pacman.next_direction = Direction.RIGHT
                elif event.key == pygame.K_SPACE and (self.game_over or self.won):
                    self.reset_game()
        return True
    
    def update(self):
        if self.game_over or self.won:
            return
        
        # Update Pacman
        self.pacman.update(self.maze)
        
        # Check for pellet collection
        cell = self.maze[self.pacman.grid_y][self.pacman.grid_x]
        if cell == 2:
            self.score += 10
            self.maze[self.pacman.grid_y][self.pacman.grid_x] = 0
            self.pellets_eaten += 1
            self.sound_manager.play('chomp')
            
            # Update high score
            if self.score > self.high_score:
                self.high_score = self.score
                self.save_high_score()
                
        elif cell == 3:
            self.score += 50
            self.maze[self.pacman.grid_y][self.pacman.grid_x] = 0
            self.pellets_eaten += 1
            # Frighten ghosts
            for ghost in self.ghosts:
                ghost.frightened = True
                ghost.frightened_timer = 180  # 3 seconds at 60 FPS
        
        # Update Ghosts with unique AI
        for i, ghost in enumerate(self.ghosts):
            other_ghosts = [g for j, g in enumerate(self.ghosts) if j != i]
            ghost.update(self.pacman, self.maze, other_ghosts)
            
            # Check collision with Pacman (using grid positions)
            if ghost.grid_x == self.pacman.grid_x and ghost.grid_y == self.pacman.grid_y:
                if ghost.frightened:
                    self.score += 200
                    self.sound_manager.play('eat_ghost')
                    ghost.reset()
                    
                    # Update high score
                    if self.score > self.high_score:
                        self.high_score = self.score
                        self.save_high_score()
                else:
                    self.sound_manager.play('death')
                    self.lives -= 1
                    if self.lives <= 0:
                        self.game_over = True
                    else:
                        self.reset_positions()
        
        # Update fruit
        self.fruit.update()
        self.fruit_spawn_timer -= 1
        if self.fruit_spawn_timer <= 0 and not self.fruit.active:
            self.fruit.spawn(self.maze)
            self.fruit_spawn_timer = 600
        
        # Check fruit collection
        if self.fruit.active and self.fruit.x == self.pacman.grid_x and self.fruit.y == self.pacman.grid_y:
            self.score += self.fruit.get_score()
            self.sound_manager.play('fruit')
            self.fruit.active = False
            
            # Update high score
            if self.score > self.high_score:
                self.high_score = self.score
                self.save_high_score()
        
        # Check win condition
        if self.pellets_eaten >= self.total_pellets:
            self.won = True
            if self.score > self.high_score:
                self.high_score = self.score
                self.save_high_score()
    
    def reset_positions(self):
        self.pacman.grid_x = 12
        self.pacman.grid_y = 15
        self.pacman.x = 12.0
        self.pacman.y = 15.0
        self.pacman.direction = Direction.NONE
        for ghost in self.ghosts:
            ghost.reset()
    
    def reset_game(self):
        self.maze = [row[:] for row in MAZE]
        self.score = 0
        self.lives = 3
        self.game_over = False
        self.won = False
        self.pellets_eaten = 0
        self.fruit.active = False
        self.fruit_spawn_timer = 600
        self.reset_positions()
    
    def draw(self):
        self.screen.fill(BLACK)
        
        # Draw maze
        for y in range(MAZE_HEIGHT):
            for x in range(MAZE_WIDTH):
                cell = self.maze[y][x]
                rect = pygame.Rect(x * CELL_SIZE, y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
                
                if cell == 1:  # Wall
                    pygame.draw.rect(self.screen, BLUE, rect)
                    pygame.draw.rect(self.screen, DARK_BLUE, rect, 1)
                elif cell == 2:  # Pellet
                    center = (x * CELL_SIZE + CELL_SIZE // 2, y * CELL_SIZE + CELL_SIZE // 2)
                    pygame.draw.circle(self.screen, WHITE, center, 3)
                elif cell == 3:  # Power pellet
                    center = (x * CELL_SIZE + CELL_SIZE // 2, y * CELL_SIZE + CELL_SIZE // 2)
                    pygame.draw.circle(self.screen, WHITE, center, 6)
        
        # Draw fruit
        self.fruit.draw(self.screen)
        
        # Draw Ghosts
        for ghost in self.ghosts:
            ghost.draw(self.screen)
        
        # Draw Pacman
        self.pacman.draw(self.screen)
        
        # Draw UI
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        high_score_text = self.small_font.render(f"High: {self.high_score}", True, YELLOW)
        lives_text = self.font.render(f"Lives: {self.lives}", True, WHITE)
        
        ui_y = MAZE_HEIGHT * CELL_SIZE + 10
        self.screen.blit(score_text, (10, ui_y))
        self.screen.blit(high_score_text, (10, ui_y + 35))
        self.screen.blit(lives_text, (400, ui_y))
        
        # Draw ghost personalities info
        info_x = 550
        info_texts = [
            ("Blinky: Chaser", RED),
            ("Pinky: Ambusher", PINK),
            ("Inky: Flanker", CYAN),
            ("Clyde: Shy", ORANGE)
        ]
        for i, (text, color) in enumerate(info_texts):
            info_surface = self.small_font.render(text, True, color)
            self.screen.blit(info_surface, (info_x, ui_y + i * 20))
        
        if self.game_over:
            game_over_text = self.font.render("GAME OVER! Press SPACE to restart", True, RED)
            text_rect = game_over_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
            # Draw shadow
            shadow_rect = text_rect.copy()
            shadow_rect.x += 2
            shadow_rect.y += 2
            shadow_text = self.font.render("GAME OVER! Press SPACE to restart", True, BLACK)
            self.screen.blit(shadow_text, shadow_rect)
            self.screen.blit(game_over_text, text_rect)
        elif self.won:
            won_text = self.font.render("YOU WIN! Press SPACE to restart", True, YELLOW)
            text_rect = won_text.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2))
            # Draw shadow
            shadow_rect = text_rect.copy()
            shadow_rect.x += 2
            shadow_rect.y += 2
            shadow_text = self.font.render("YOU WIN! Press SPACE to restart", True, BLACK)
            self.screen.blit(shadow_text, shadow_rect)
            self.screen.blit(won_text, text_rect)
        
        pygame.display.flip()
    
    def run(self):
        running = True
        while running:
            running = self.handle_input()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()
