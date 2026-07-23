"""
Rendering system and pixel art generation for Don't Sleep With The Fishes 2D
"""
import pygame
import os
import sys
import math
import random
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, COLORS, FPS, GAME_TITLE,
)
from core import TimeOfDay, GameState

@dataclass
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    color: Tuple[int, int, int]
    size: float
    life: float
    max_life: float
    gravity: float = 0

class PixelArtGenerator:
    """Generates pixel art sprites programmatically."""
    
    @staticmethod
    def create_fish(size: int = 32, color: Tuple = None) -> pygame.Surface:
        """Create a pixel art fish."""
        if color is None:
            color = COLORS['fish_silver']
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        s = size // 8  # Scale factor
        
        # Body
        body_color = color
        # Main body ellipse
        pygame.draw.ellipse(surf, body_color, (2*s, 3*s, 4*s, 2*s))
        # Tail
        pygame.draw.polygon(surf, body_color, [
            (1*s, 4*s), (0, 3*s), (0, 5*s)
        ])
        # Fin
        pygame.draw.polygon(surf, body_color, [
            (3*s, 3*s), (4*s, 1*s), (5*s, 3*s)
        ])
        # Eye
        pygame.draw.circle(surf, (0, 0, 0), (6*s, 4*s), s//2)
        # Highlight
        pygame.draw.circle(surf, (255, 255, 255), (6*s, 3*s), s//4)
        
        return surf
    
    @staticmethod
    def create_shark(size: int = 64) -> pygame.Surface:
        """Create a pixel art shark."""
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        s = size // 16
        color = (100, 100, 110)
        dark = (70, 70, 80)
        
        # Body
        pygame.draw.ellipse(surf, color, (2*s, 5*s, 10*s, 6*s))
        # Tail
        pygame.draw.polygon(surf, color, [
            (1*s, 8*s), (0, 4*s), (0, 12*s)
        ])
        # Dorsal fin
        pygame.draw.polygon(surf, dark, [
            (6*s, 5*s), (7*s, 2*s), (9*s, 5*s)
        ])
        # Pectoral fin
        pygame.draw.polygon(surf, color, [
            (4*s, 10*s), (2*s, 12*s), (6*s, 10*s)
        ])
        # Eye
        pygame.draw.circle(surf, (0, 0, 0), (10*s, 7*s), s)
        # Teeth
        for i in range(3):
            pygame.draw.polygon(surf, (255, 255, 255), [
                (12*s, 6*s + i*2*s), (13*s, 7*s + i*2*s), (12*s, 8*s + i*2*s)
            ])
        # Gills
        for i in range(3):
            pygame.draw.line(surf, dark, (5*s, 6*s + i*2*s), (7*s, 6*s + i*2*s), 1)
        
        return surf
    
    @staticmethod
    def create_raft(size: int = 128) -> pygame.Surface:
        """Create a pixel art raft."""
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        s = size // 32
        wood_dark = (80, 50, 20)
        wood_light = (120, 80, 40)
        wood_mid = (100, 65, 30)
        
        # Base logs
        for i in range(6):
            x = i * 5 * s
            y = 20 * s
            color = wood_dark if i % 2 == 0 else wood_mid
            pygame.draw.rect(surf, color, (x, y, 5*s, 8*s))
            # Wood grain
            for g in range(2):
                pygame.draw.line(surf, wood_light, (x + 1*s, y + 2*s + g*3*s), 
                                (x + 4*s, y + 2*s + g*3*s), 1)
        
        # Cross beams
        for i in range(2):
            y = 20*s + i*7*s
            pygame.draw.rect(surf, wood_mid, (0, y, 30*s, 2*s))
            for g in range(5):
                pygame.draw.line(surf, wood_light, (g*6*s, y), (g*6*s, y+2*s), 1)
        
        # Mast
        pygame.draw.rect(surf, wood_dark, (14*s, 8*s, 2*s, 14*s))
        # Sail
        sail_points = [(16*s, 8*s), (26*s, 14*s), (16*s, 20*s)]
        pygame.draw.polygon(surf, (200, 200, 200), sail_points)
        pygame.draw.polygon(surf, (150, 150, 150), sail_points, 1)
        
        # Storage chest
        pygame.draw.rect(surf, wood_dark, (2*s, 16*s, 6*s, 6*s))
        pygame.draw.rect(surf, wood_light, (3*s, 16*s, 4*s, 2*s))
        # Lock
        pygame.draw.rect(surf, (100, 100, 100), (5*s, 18*s, 2*s, 2*s))
        
        return surf
    
    @staticmethod
    def create_item_icon(item_id: str, size: int = 32) -> pygame.Surface:
        """Create an icon for an item."""
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        s = size // 8
        
        # Item type colors
        type_colors = {
            'food': COLORS['food_orange'],
            'water': COLORS['water_blue'],
            'medical': COLORS['med_red'],
            'tool': COLORS['metal_gray'],
            'material': COLORS['wood_brown'],
            'special': COLORS['special_gold'],
        }
        
        # Default colors per item
        item_colors = {
            'fish_raw': COLORS['fish_silver'],
            'fish_cooked': (200, 120, 40),
            'fish_soup': (180, 100, 30),
            'canned_food': (150, 150, 50),
            'rations': (180, 100, 30),
            'seaweed': (60, 150, 60),
            'seabird_meat': (150, 100, 50),
            'water_salt': (100, 180, 220),
            'water_purified': (80, 160, 240),
            'water_rain': (100, 200, 255),
            'coconut_water': (255, 255, 200),
            'medicine': (200, 50, 50),
            'bandages': (255, 255, 255),
            'painkillers': (200, 200, 255),
            'antibiotics': (100, 200, 100),
            'herbs': (80, 180, 80),
            'knife': (180, 180, 190),
            'fishing_rod': (120, 100, 60),
            'spear': (150, 150, 160),
            'water_catcher': (100, 200, 255),
            'lighter': (255, 150, 50),
            'flare': (255, 100, 50),
            'binoculars': (100, 100, 100),
            'compass': (180, 150, 80),
            'repair_kit': (150, 100, 50),
            'shark_repellent': (100, 200, 100),
            'container': (150, 150, 150),
            'fire': (255, 120, 30),
            'wood': (120, 80, 40),
            'cloth': (200, 200, 220),
            'rope': (160, 140, 100),
            'metal_scrap': (140, 140, 150),
            'plastic_sheet': (200, 200, 220),
            'tape': (180, 180, 100),
            'chemicals': (100, 200, 200),
            'electronics': (100, 100, 200),
            'bones': (220, 220, 200),
            'signal': (255, 215, 0),
            'map_fragment': (200, 180, 100),
            'log': (100, 80, 40),
            'artifact': (255, 215, 0),
        }
        
        color = item_colors.get(item_id, type_colors.get('material', (128, 128, 128)))
        
        # Draw based on item category
        item_data = ITEMS.get(item_id, {})
        item_type = item_data.get('type', 'material')
        
        if item_type == 'food':
            if 'fish' in item_id:
                # Fish shape
                pygame.draw.ellipse(surf, color, (s, 3*s, 5*s, 2*s))
                pygame.draw.polygon(surf, color, [(0, 4*s), (s, 3*s), (s, 5*s)])
            elif 'canned' in item_id:
                pygame.draw.rect(surf, color, (2*s, 2*s, 4*s, 4*s))
                pygame.draw.rect(surf, (min(255, color[0]+50), min(255, color[1]+50), min(255, color[2]+50)), 
                               (2*s, 2*s, 4*s, 1*s))
            elif 'coconut' in item_id:
                pygame.draw.circle(surf, color, (4*s, 4*s), 3*s)
                pygame.draw.circle(surf, (max(0, color[0]-30), max(0, color[1]-30), max(0, color[2]-30)), 
                                 (4*s, 4*s), 3*s, 1)
                # Coconut hairs
                pygame.draw.line(surf, (80, 60, 30), (4*s, s), (4*s, 2*s), 1)
            else:
                pygame.draw.rect(surf, color, (2*s, 2*s, 4*s, 4*s))
                
        elif item_type == 'water':
            # Water droplet
            pygame.draw.polygon(surf, color, [
                (4*s, s), (7*s, 4*s), (4*s, 7*s), (s, 4*s)
            ])
            # Highlight
            pygame.draw.polygon(surf, (min(255, color[0]+80), min(255, color[1]+80), min(255, color[2]+80)), [
                (4*s, 2*s), (5*s, 4*s), (4*s, 5*s), (3*s, 4*s)
            ])
            
        elif item_type == 'medical':
            # Cross symbol
            pygame.draw.rect(surf, (255, 255, 255), (3*s, s, 2*s, 6*s))
            pygame.draw.rect(surf, (255, 255, 255), (s, 3*s, 6*s, 2*s))
            # Container
            if 'medicine' in item_id or 'antibiotics' in item_id:
                pygame.draw.rect(surf, color, (s, 5*s, 6*s, 2*s))
                pygame.draw.rect(surf, (min(255, color[0]+30), min(255, color[1]+30), min(255, color[2]+30)), 
                               (s, 5*s, 6*s, 1*s))
                
        elif item_type == 'tool':
            if 'knife' in item_id:
                # Knife
                pygame.draw.rect(surf, (180, 180, 190), (4*s, s, 1*s, 5*s))  # Blade
                pygame.draw.rect(surf, (100, 80, 40), (3*s, 5*s, 3*s, 2*s))  # Handle
            elif 'rod' in item_id or 'spear' in item_id:
                # Long tool
                pygame.draw.line(surf, color, (4*s, s), (4*s, 7*s), 2)
                if 'spear' in item_id:
                    pygame.draw.polygon(surf, (180, 180, 190), [(4*s, s), (3*s, 2*s), (5*s, 2*s)])
            elif 'lighter' in item_id:
                pygame.draw.rect(surf, color, (3*s, 2*s, 2*s, 4*s))
                pygame.draw.polygon(surf, (255, 200, 50), [(4*s, s), (3*s, 2*s), (5*s, 2*s)])  # Flame
            elif 'flare' in item_id:
                pygame.draw.rect(surf, color, (3*s, 2*s, 2*s, 4*s))
                pygame.draw.polygon(surf, (255, 100, 50), [(4*s, s), (3*s, 2*s), (5*s, 2*s)])
            elif 'binoculars' in item_id:
                pygame.draw.circle(surf, color, (3*s, 4*s), 2*s)
                pygame.draw.circle(surf, color, (5*s, 4*s), 2*s)
                pygame.draw.line(surf, color, (3*s, 4*s), (5*s, 4*s), 2)
            elif 'compass' in item_id:
                pygame.draw.circle(surf, color, (4*s, 4*s), 3*s, 2)
                pygame.draw.line(surf, (255, 50, 50), (4*s, 4*s), (4*s, s), 2)
                pygame.draw.line(surf, color, (4*s, 4*s), (6*s, 6*s), 1)
                pygame.draw.line(surf, color, (4*s, 4*s), (2*s, 6*s), 1)
            elif 'water_catcher' in item_id:
                pygame.draw.polygon(surf, color, [(2*s, 6*s), (6*s, 6*s), (4*s, 2*s)])
                pygame.draw.rect(surf, (100, 100, 100), (3*s, 6*s, 2*s, 2*s))
            else:
                pygame.draw.rect(surf, color, (2*s, 2*s, 4*s, 4*s))
                
        elif item_type == 'material':
            if item_id == 'wood':
                for i in range(3):
                    pygame.draw.rect(surf, color, (s, s + i*2*s, 6*s, 2*s))
                    pygame.draw.line(surf, (min(255, color[0]+20), min(255, color[1]+20), min(255, color[2]+20)), 
                                   (s, s + i*2*s), (7*s, s + i*2*s), 1)
            elif item_id == 'cloth':
                pygame.draw.rect(surf, color, (s, s, 6*s, 6*s))
                # Fold lines
                for i in range(2):
                    pygame.draw.line(surf, (max(0, color[0]-20), max(0, color[1]-20), max(0, color[2]-20)), 
                                   (s, s + 2*s + i*2*s), (7*s, s + 2*s + i*2*s), 1)
            elif item_id == 'rope':
                pygame.draw.line(surf, color, (4*s, s), (4*s, 7*s), 3)
                # Twist lines
                for i in range(5):
                    y = s + i*1.2*s
                    pygame.draw.line(surf, (max(0, color[0]-20), max(0, color[1]-20), max(0, color[2]-20)), 
                                   (3*s, y), (5*s, y), 1)
            elif item_id == 'metal_scrap':
                pygame.draw.polygon(surf, color, [(2*s, 4*s), (4*s, s), (6*s, 4*s), (4*s, 7*s)])
                pygame.draw.line(surf, (min(255, color[0]+30), min(255, color[1]+30), min(255, color[2]+30)), 
                               (4*s, s), (4*s, 7*s), 1)
                pygame.draw.line(surf, (min(255, color[0]+30), min(255, color[1]+30), min(255, color[2]+30)), 
                               (2*s, 4*s), (6*s, 4*s), 1)
            elif item_id == 'plastic_sheet':
                pygame.draw.rect(surf, color, (s, s, 6*s, 6*s))
                pygame.draw.rect(surf, (min(255, color[0]+50), min(255, color[1]+50), min(255, color[2]+50)), 
                               (s, s, 6*s, 6*s), 1)
            elif item_id == 'tape':
                pygame.draw.rect(surf, color, (s, 3*s, 6*s, 2*s))
                # Tape pattern
                for i in range(3):
                    pygame.draw.line(surf, (min(255, color[0]+30), min(255, color[1]+30), min(255, color[2]+30)), 
                                   (s + i*2*s, 3*s), (s + i*2*s, 5*s), 1)
            elif item_id == 'chemicals':
                pygame.draw.rect(surf, (50, 50, 60), (2*s, s, 4*s, 5*s))
                pygame.draw.rect(surf, color, (2*s, s, 4*s, 2*s))
                pygame.draw.line(surf, (255, 255, 255), (4*s, s), (4*s, 6*s), 1)
            elif item_id == 'electronics':
                pygame.draw.rect(surf, (40, 40, 50), (s, s, 6*s, 6*s))
                # Circuit lines
                for i in range(3):
                    pygame.draw.line(surf, color, (s, s + i*2*s), (7*s, s + i*2*s), 1)
                    pygame.draw.line(surf, color, (s + i*2*s, s), (s + i*2*s, 7*s), 1)
            elif item_id == 'bones':
                pygame.draw.line(surf, color, (4*s, s), (4*s, 7*s), 2)
                pygame.draw.circle(surf, color, (4*s, s), s)
                pygame.draw.circle(surf, color, (4*s, 7*s), s)
            elif item_id == 'container':
                pygame.draw.rect(surf, color, (2*s, 2*s, 4*s, 4*s), 2)
                pygame.draw.rect(surf, color, (3*s, s, 2*s, 1*s))
            elif item_id == 'fire':
                # Fire
                pygame.draw.polygon(surf, (255, 150, 30), [(4*s, 6*s), (2*s, 4*s), (3*s, 4*s), (4*s, 2*s), (5*s, 4*s), (6*s, 4*s)])
                pygame.draw.polygon(surf, (255, 220, 50), [(4*s, 5*s), (3*s, 4*s), (3.5*s, 4*s), (4*s, 3*s), (4.5*s, 4*s), (5*s, 4*s)])
            else:
                pygame.draw.rect(surf, color, (2*s, 2*s, 4*s, 4*s))
                
        elif item_type == 'special':
            if 'signal' in item_id or 'artifact' in item_id:
                # Glowing artifact
                pygame.draw.circle(surf, color, (4*s, 4*s), 3*s)
                pygame.draw.circle(surf, (min(255, color[0]+50), min(255, color[1]+50), min(255, color[2]+50)), 
                                 (4*s, 4*s), 2*s)
                # Star shape
                for i in range(8):
                    angle = i * math.pi / 4
                    x1 = 4*s + math.cos(angle) * 3*s
                    y1 = 4*s + math.sin(angle) * 3*s
                    x2 = 4*s + math.cos(angle) * 4*s
                    y2 = 4*s + math.sin(angle) * 4*s
                    pygame.draw.line(surf, (255, 255, 200), (x1, y1), (x2, y2), 2)
            elif 'map' in item_id:
                pygame.draw.rect(surf, (200, 180, 100), (s, s, 6*s, 6*s))
                # Map lines
                for i in range(3):
                    pygame.draw.line(surf, (150, 120, 60), (s, s + i*2*s), (7*s, s + i*2*s), 1)
                    pygame.draw.line(surf, (150, 120, 60), (s + i*2*s, s), (s + i*2*s, 7*s), 1)
                # X marks spot
                pygame.draw.line(surf, (255, 50, 50), (3*s, 3*s), (5*s, 5*s), 2)
                pygame.draw.line(surf, (255, 50, 50), (5*s, 3*s), (3*s, 5*s), 2)
            elif 'log' in item_id:
                pygame.draw.rect(surf, (100, 80, 40), (s, s, 6*s, 6*s))
                pygame.draw.rect(surf, (150, 120, 80), (s, s, 6*s, 6*s), 1)
                # Pages
                for i in range(3):
                    pygame.draw.line(surf, (255, 255, 255), (2*s, 2*s + i*s), (6*s, 2*s + i*s), 1)
            else:
                pygame.draw.circle(surf, color, (4*s, 4*s), 3*s)
        
        return surf
    
    @staticmethod
    def create_background(time_of_day: TimeOfDay, width: int, height: int) -> pygame.Surface:
        """Create a background based on time of day."""
        surf = pygame.Surface((width, height))
        s = max(width, height) // 100
        
        if time_of_day == TimeOfDay.DAWN:
            # Dawn gradient
            for y in range(height):
                ratio = y / height
                r = int(15 + ratio * 30)
                g = int(15 + ratio * 40)
                b = int(35 + ratio * 60)
                pygame.draw.line(surf, (r, g, b), (0, y), (width, y))
            # Sun
            sun_x = width - 100
            sun_y = 100
            for r in range(50, 0, -5):
                alpha = int(255 * (r / 50) * 0.3)
                color = (255, 200, 100, alpha)
                pygame.draw.circle(surf, color, (sun_x, sun_y), r)
                
        elif time_of_day == TimeOfDay.DAY:
            # Day gradient
            for y in range(height):
                ratio = y / height
                r = int(10 + ratio * 20)
                g = int(25 + ratio * 30)
                b = int(55 + ratio * 80)
                pygame.draw.line(surf, (r, g, b), (0, y), (width, y))
            # Sun
            pygame.draw.circle(surf, (255, 255, 200), (width - 80, 80), 40)
            pygame.draw.circle(surf, (255, 255, 150), (width - 80, 80), 30)
            
        elif time_of_day == TimeOfDay.DUSK:
            # Dusk gradient
            for y in range(height):
                ratio = y / height
                r = int(30 + ratio * 40)
                g = int(20 + ratio * 30)
                b = int(50 + ratio * 60)
                pygame.draw.line(surf, (r, g, b), (0, y), (width, y))
            # Sun setting
            pygame.draw.circle(surf, (255, 150, 50), (width - 100, height - 100), 50)
            pygame.draw.circle(surf, (255, 200, 100), (width - 100, height - 100), 35)
            
        else:  # NIGHT
            # Night gradient
            for y in range(height):
                ratio = y / height
                r = int(5 + ratio * 10)
                g = int(10 + ratio * 15)
                b = int(30 + ratio * 40)
                pygame.draw.line(surf, (r, g, b), (0, y), (width, y))
            # Stars
            random.seed(42)  # Consistent stars
            for _ in range(100):
                x = random.randint(0, width)
                y = random.randint(0, height // 2)
                brightness = random.randint(150, 255)
                size = random.randint(1, 3)
                pygame.draw.circle(surf, (brightness, brightness, brightness), (x, y), size)
            # Moon
            pygame.draw.circle(surf, (200, 200, 220), (100, 100), 40)
            pygame.draw.circle(surf, (180, 180, 200), (110, 90), 35)
        
        # Ocean surface (bottom portion)
        ocean_height = height // 3
        ocean_y = height - ocean_height
        
        for y in range(ocean_height):
            ratio = y / ocean_height
            if time_of_day == TimeOfDay.NIGHT:
                r = int(5 + ratio * 10)
                g = int(10 + ratio * 15)
                b = int(30 + ratio * 40)
            elif time_of_day == TimeOfDay.DUSK:
                r = int(20 + ratio * 30)
                g = int(15 + ratio * 25)
                b = int(40 + ratio * 50)
            elif time_of_day == TimeOfDay.DAWN:
                r = int(10 + ratio * 20)
                g = int(15 + ratio * 30)
                b = int(35 + ratio * 55)
            else:
                r = int(5 + ratio * 15)
                g = int(20 + ratio * 35)
                b = int(45 + ratio * 80)
            
            # Add wave variation
            wave = math.sin(ratio * math.pi * 4 + (list(TimeOfDay).index(time_of_day) * 2)) * 10
            r = max(0, min(255, r + int(wave)))
            g = max(0, min(255, g + int(wave)))
            b = max(0, min(255, b + int(wave)))
            
            pygame.draw.line(surf, (r, g, b), (0, ocean_y + y), (width, ocean_y + y))
        
        # Wave highlights
        for i in range(10):
            x = (i * width // 10) + int(math.sin(i * 0.5) * 20)
            y = ocean_y + int(math.sin(i * 0.7) * 10)
            highlight_color = tuple(min(255, c + 30) for c in surf.get_at((x, y))[:3])
            pygame.draw.line(surf, highlight_color, (x, y), (x + 30, y), 1)
        
        return surf
    
    @staticmethod
    def create_water_particles(count: int, width: int, height: int) -> List[Particle]:
        """Create water particle effects."""
        particles = []
        ocean_y = height * 2 // 3
        for _ in range(count):
            x = random.randint(0, width)
            y = random.randint(ocean_y, height)
            particles.append(Particle(
                x=x, y=y,
                vx=random.uniform(-0.5, 0.5),
                vy=random.uniform(-1, 0),
                color=(100, 150, 255, 128),
                size=random.uniform(1, 3),
                life=random.uniform(0.5, 2.0),
                max_life=2.0,
                gravity=0.1
            ))
        return particles


class Renderer:
    """Main rendering system."""
    
    def __init__(self, game):
        self.game = game
        self.screen = None
        self.clock = None
        self.font_manager = None
        self.ui_manager = None
        
        # Cached backgrounds
        self.backgrounds: Dict[TimeOfDay, pygame.Surface] = {}
        self.current_bg: Optional[pygame.Surface] = None
        self.bg_transition = 0.0
        self.prev_bg: Optional[pygame.Surface] = None
        
        # Sprite cache
        self.sprites: Dict[str, pygame.Surface] = {}
        self.item_icons: Dict[str, pygame.Surface] = {}
        
        # Particles
        self.particles: List[Particle] = []
        
        # Screen shake
        self.shake_intensity = 0
        self.shake_duration = 0
        self.shake_offset = (0, 0)
        
        # Animation timers
        self.water_anim_timer = 0
        self.raft_bob = 0
        
        # Initialize pixel art
        self._generate_sprites()
    
    def _generate_sprites(self):
        """Pre-generate all pixel art sprites."""
        # Fish sprites
        self.sprites['fish_raw'] = PixelArtGenerator.create_fish(32, COLORS['fish_silver'])
        self.sprites['fish_cooked'] = PixelArtGenerator.create_fish(32, (200, 120, 40))
        self.sprites['shark'] = PixelArtGenerator.create_shark(64)
        self.sprites['raft'] = PixelArtGenerator.create_raft(128)
        
        # UI elements
        self.sprites['heart_full'] = self._create_heart(True)
        self.sprites['heart_empty'] = self._create_heart(False)
        self.sprites['water_drop'] = self._create_water_drop()
        self.sprites['food_icon'] = self._create_food_icon()
        self.sprites['brain_icon'] = self._create_brain_icon()
        self.sprites['bolt_icon'] = self._create_bolt_icon()
        
        # Generate item icons
        from config import ITEMS
        for item_id in ITEMS:
            self.item_icons[item_id] = PixelArtGenerator.create_item_icon(item_id, 32)
        
        # Generate backgrounds
        for tod in TimeOfDay:
            self.backgrounds[tod] = PixelArtGenerator.create_background(tod, SCREEN_WIDTH, SCREEN_HEIGHT)
        
        self.current_bg = self.backgrounds[TimeOfDay.DAY]
    
    def _create_heart(self, filled: bool) -> pygame.Surface:
        surf = pygame.Surface((16, 16), pygame.SRCALPHA)
        color = COLORS['health_high'] if filled else (60, 20, 20)
        # Heart shape
        pygame.draw.polygon(surf, color, [
            (8, 2), (12, 0), (16, 4), (16, 8), (8, 14), (0, 8), (0, 4), (4, 0)
        ])
        if not filled:
            pygame.draw.polygon(surf, (60, 20, 20), [
                (8, 2), (12, 0), (16, 4), (16, 8), (8, 14), (0, 8), (0, 4), (4, 0)
            ], 1)
        return surf
    
    def _create_water_drop(self) -> pygame.Surface:
        surf = pygame.Surface((16, 16), pygame.SRCALPHA)
        color = COLORS['water_blue']
        pygame.draw.polygon(surf, color, [
            (8, 1), (14, 7), (8, 13), (2, 7)
        ])
        pygame.draw.polygon(surf, (min(255, color[0]+80), min(255, color[1]+80), min(255, color[2]+80)), [
            (8, 4), (11, 7), (8, 10), (5, 7)
        ])
        return surf
    
    def _create_food_icon(self) -> pygame.Surface:
        surf = pygame.Surface((16, 16), pygame.SRCALPHA)
        color = COLORS['food_orange']
        # Fish
        pygame.draw.ellipse(surf, color, (1, 5, 10, 5))
        pygame.draw.polygon(surf, color, [(0, 7), (1, 5), (1, 9)])
        return surf
    
    def _create_brain_icon(self) -> pygame.Surface:
        surf = pygame.Surface((16, 16), pygame.SRCALPHA)
        color = COLORS['text_blue']
        pygame.draw.ellipse(surf, color, (2, 2, 12, 12))
        # Brain folds
        for i in range(3):
            pygame.draw.line(surf, (max(0, color[0]-30), max(0, color[1]-30), max(0, color[2]-30)),
                           (3, 4 + i*3), (13, 4 + i*3), 1)
        return surf
    
    def _create_bolt_icon(self) -> pygame.Surface:
        surf = pygame.Surface((16, 16), pygame.SRCALPHA)
        color = COLORS['text_yellow']
        pygame.draw.polygon(surf, color, [
            (8, 1), (11, 7), (9, 7), (12, 15), (5, 9), (7, 9), (4, 1)
        ])
        return surf
    
    def init_display(self):
        """Initialize pygame display."""
        pygame.init()
        pygame.display.set_caption(GAME_TITLE)
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.font_manager = self.game.ui_manager.font_manager
    
    def update_background(self, time_of_day: TimeOfDay):
        """Update background with smooth transition."""
        target_bg = self.backgrounds[time_of_day]
        if target_bg != self.current_bg:
            self.prev_bg = self.current_bg
            self.current_bg = target_bg
            self.bg_transition = 1.0  # 1 second transition
    
    def add_screen_shake(self, intensity: float, duration: float):
        """Add screen shake effect."""
        self.shake_intensity = max(self.shake_intensity, intensity)
        self.shake_duration = max(self.shake_duration, duration)
    
    def update_particles(self, dt: float):
        """Update particle systems."""
        # Water particles
        self.water_anim_timer += dt
        if len(self.particles) < 50 and random.random() < 0.3:
            ocean_y = SCREEN_HEIGHT * 2 // 3
            self.particles.append(Particle(
                x=random.randint(0, SCREEN_WIDTH),
                y=random.randint(ocean_y, SCREEN_HEIGHT),
                vx=random.uniform(-0.5, 0.5),
                vy=random.uniform(-1, 0),
                color=(100, 150, 255, 128),
                size=random.uniform(1, 3),
                life=random.uniform(0.5, 2.0),
                max_life=2.0,
                gravity=0.1
            ))
        
        # Update existing particles
        new_particles = []
        for p in self.particles:
            p.x += p.vx * dt * 60
            p.y += p.vy * dt * 60
            p.vy += p.gravity * dt * 60
            p.life -= dt
            if p.life > 0:
                new_particles.append(p)
        self.particles = new_particles
        
        # Raft bobbing
        self.raft_bob = math.sin(self.water_anim_timer * 2) * 3
    
    def update_shake(self, dt: float):
        """Update screen shake."""
        if self.shake_duration > 0:
            self.shake_duration -= dt
            self.shake_offset = (
                random.uniform(-self.shake_intensity, self.shake_intensity),
                random.uniform(-self.shake_intensity, self.shake_intensity)
            )
            self.shake_intensity *= 0.9
        else:
            self.shake_offset = (0, 0)
            self.shake_intensity = 0
    
    def update_bg_transition(self, dt: float):
        """Update background transition."""
        if self.bg_transition > 0:
            self.bg_transition -= dt
    
    def draw_world(self):
        """Draw the game world (background, raft, ocean)."""
        # Draw background
        if self.bg_transition > 0 and self.prev_bg:
            # Crossfade
            alpha = int(255 * (1 - self.bg_transition))
            self.screen.blit(self.prev_bg, (0, 0))
            temp = self.current_bg.copy()
            temp.set_alpha(alpha)
            self.screen.blit(temp, (0, 0))
        else:
            self.screen.blit(self.current_bg, (0, 0))
        
        # Draw particles
        for p in self.particles:
            alpha = int(255 * (p.life / p.max_life))
            color = (*p.color[:3], alpha) if len(p.color) == 3 else p.color
            particle_surf = pygame.Surface((int(p.size * 2), int(p.size * 2)), pygame.SRCALPHA)
            pygame.draw.circle(particle_surf, color, (int(p.size), int(p.size)), int(p.size))
            self.screen.blit(particle_surf, (p.x - p.size, p.y - p.size))
        
        # Draw raft (centered horizontally, on ocean surface)
        if self.game.state == GameState.PLAYING:
            ocean_y = SCREEN_HEIGHT * 2 // 3
            raft_x = SCREEN_WIDTH // 2 - 64
            raft_y = ocean_y - 80 + self.raft_bob
            
            # Raft shadow
            shadow_surf = pygame.Surface((128, 20), pygame.SRCALPHA)
            pygame.draw.ellipse(shadow_surf, (0, 0, 0, 80), (0, 0, 128, 20))
            self.screen.blit(shadow_surf, (raft_x, ocean_y + 20))
            
            # Raft
            self.screen.blit(self.sprites['raft'], (raft_x, raft_y + self.shake_offset[1]))
            
            # Day/night indicator on raft
            time_mgr = self.game.time_manager
            if time_mgr.is_night:
                # Lantern light
                light_surf = pygame.Surface((60, 60), pygame.SRCALPHA)
                for r in range(30, 0, -5):
                    alpha = int(100 * (r / 30))
                    pygame.draw.circle(light_surf, (255, 220, 100, alpha), (30, 30), r)
                self.screen.blit(light_surf, (raft_x + 34, raft_y - 30), special_flags=pygame.BLEND_ADD)
        
        # Draw sharks if at night (visual only)
        if self.game.state == GameState.PLAYING and self.game.time_manager.is_night:
            ocean_y = SCREEN_HEIGHT * 2 // 3
            for i in range(3):
                x = (i * 200 + int(self.water_anim_timer * 50)) % (SCREEN_WIDTH + 100) - 50
                y = ocean_y + 30 + math.sin(self.water_anim_timer * 3 + i) * 10
                fin_surf = pygame.Surface((30, 15), pygame.SRCALPHA)
                pygame.draw.polygon(fin_surf, (80, 80, 90), [(0, 15), (15, 0), (30, 15)])
                self.screen.blit(fin_surf, (x, y))
    
    def draw_hud_overlay(self):
        """Draw additional HUD elements on top of world."""
        if self.game.state != GameState.PLAYING:
            return
        
        player = self.game.player
        
        # Quick stat icons top-right
        icon_x = SCREEN_WIDTH - 250
        icon_y = 20
        spacing = 30
        
        stats_icons = [
            ('health', self.sprites['heart_full'], self.sprites['heart_empty']),
            ('thirst', self.sprites['water_drop'], None),
            ('hunger', self.sprites['food_icon'], None),
            ('sanity', self.sprites['brain_icon'], None),
            ('energy', self.sprites['bolt_icon'], None),
        ]
        
        for i, (stat_id, full_icon, empty_icon) in enumerate(stats_icons):
            value = player.stats.get(stat_id, 0)
            max_val = player.max_stats.get(stat_id, 100)
            ratio = value / max_val
            num_icons = 5
            
            x = icon_x + i * spacing
            y = icon_y
            
            for j in range(num_icons):
                icon_y_pos = y + j * 18
                if j < ratio * num_icons:
                    if full_icon:
                        self.screen.blit(full_icon, (x, icon_y_pos))
                elif empty_icon:
                    self.screen.blit(empty_icon, (x, icon_y_pos))
    
    def draw(self):
        """Main draw call."""
        if not self.screen:
            return
        
        # Apply screen shake
        shake_x, shake_y = self.shake_offset
        
        # Clear screen
        self.screen.fill(COLORS['bg_dark'])
        
        # Draw world
        self.draw_world()
        
        # Draw HUD overlay
        self.draw_hud_overlay()
        
        # Draw UI
        self.game.ui_manager.draw(self.screen)
        
        # Apply shake to final display
        if shake_x != 0 or shake_y != 0:
            # This is handled by blitting to a temp surface
            pass
        
        pygame.display.flip()


class AnimationManager:
    """Manages visual animations and effects."""
    
    def __init__(self, renderer: Renderer):
        self.renderer = renderer
        self.animations: List[Dict] = []
    
    def add_floating_text(self, x: int, y: int, text: str, color: Tuple, 
                         duration: float = 2.0, velocity: Tuple = (0, -30)):
        self.animations.append({
            'type': 'floating_text',
            'x': x, 'y': y,
            'text': text,
            'color': color,
            'duration': duration,
            'timer': 0,
            'vx': velocity[0],
            'vy': velocity[1],
        })
    
    def add_hit_effect(self, x: int, y: int, color: Tuple = COLORS['text_red']):
        for _ in range(8):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(50, 150)
            self.renderer.particles.append(Particle(
                x=x, y=y,
                vx=math.cos(angle) * speed / 60,
                vy=math.sin(angle) * speed / 60,
                color=color,
                size=random.uniform(2, 5),
                life=random.uniform(0.3, 0.8),
                max_life=0.8,
                gravity=200
            ))
    
    def add_heal_effect(self, x: int, y: int):
        for _ in range(12):
            angle = random.uniform(-math.pi, 0)  # Upward
            speed = random.uniform(30, 100)
            self.renderer.particles.append(Particle(
                x=x, y=y,
                vx=math.cos(angle) * speed / 60,
                vy=math.sin(angle) * speed / 60,
                color=(100, 255, 100, 200),
                size=random.uniform(3, 6),
                life=random.uniform(0.5, 1.5),
                max_life=1.5,
                gravity=-50
            ))
    
    def add_craft_effect(self, x: int, y: int):
        for _ in range(15):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(20, 80)
            self.renderer.particles.append(Particle(
                x=x, y=y,
                vx=math.cos(angle) * speed / 60,
                vy=math.sin(angle) * speed / 60,
                color=(255, 215, 0, 220),
                size=random.uniform(2, 5),
                life=random.uniform(0.5, 1.0),
                max_life=1.0,
                gravity=0
            ))
    
    def update(self, dt: float):
        # Update floating texts
        new_anims = []
        for anim in self.animations:
            anim['timer'] += dt
            anim['x'] += anim['vx'] * dt
            anim['y'] += anim['vy'] * dt
            anim['vy'] += 50 * dt  # Gravity
            
            if anim['timer'] < anim['duration']:
                new_anims.append(anim)
        self.animations = new_anims
    
    def draw(self, surface: pygame.Surface, font_manager):
        for anim in self.animations:
            if anim['type'] == 'floating_text':
                alpha = int(255 * (1 - anim['timer'] / anim['duration']))
                font = font_manager.get_font(16)
                text_surf = font.render(anim['text'], True, anim['color'])
                text_surf.set_alpha(alpha)
                surface.blit(text_surf, (anim['x'] - text_surf.get_width() // 2, anim['y']))


# Import ITEMS for the PixelArtGenerator
from config import ITEMS