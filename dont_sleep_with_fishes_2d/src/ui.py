"""
UI system for Don't Sleep With The Fishes 2D
"""
import pygame
import os
import sys
from typing import Dict, List, Optional, Tuple, Any, Callable
from enum import Enum

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, COLORS, FPS,
    MAX_INVENTORY_SLOTS, ITEMS, CRAFTING_RECIPES, RAFT_UPGRADES,
)
from core import GameState, Game, Player, ItemStack, Inventory

class UIAnchor(Enum):
    TOP_LEFT = "top_left"
    TOP_CENTER = "top_center"
    TOP_RIGHT = "top_right"
    CENTER_LEFT = "center_left"
    CENTER = "center"
    CENTER_RIGHT = "center_right"
    BOTTOM_LEFT = "bottom_left"
    BOTTOM_CENTER = "bottom_center"
    BOTTOM_RIGHT = "bottom_right"

class UIElement:
    def __init__(self, x: int = 0, y: int = 0, width: int = 0, height: int = 0,
                 anchor: UIAnchor = UIAnchor.TOP_LEFT, visible: bool = True):
        self.rect = pygame.Rect(x, y, width, height)
        self.anchor = anchor
        self.visible = visible
        self.enabled = True
        self.parent: Optional['UIElement'] = None
        self.children: List['UIElement'] = []
        self.z_index = 0
    
    def add_child(self, child: 'UIElement'):
        child.parent = self
        self.children.append(child)
        self.children.sort(key=lambda c: c.z_index)
    
    def remove_child(self, child: 'UIElement'):
        if child in self.children:
            child.parent = None
            self.children.remove(child)
    
    def get_absolute_rect(self) -> pygame.Rect:
        if self.parent:
            parent_rect = self.parent.get_absolute_rect()
            return pygame.Rect(
                parent_rect.x + self.rect.x,
                parent_rect.y + self.rect.y,
                self.rect.width,
                self.rect.height
            )
        return self.rect
    
    def handle_event(self, event: pygame.event.Event) -> bool:
        if not self.visible or not self.enabled:
            return False
        for child in reversed(self.children):
            if child.handle_event(event):
                return True
        return self.on_event(event)
    
    def on_event(self, event: pygame.event.Event) -> bool:
        return False
    
    def update(self, dt: float):
        if not self.visible:
            return
        for child in self.children:
            child.update(dt)
        self.on_update(dt)
    
    def on_update(self, dt: float):
        pass
    
    def draw(self, surface: pygame.Surface, font_manager):
        if not self.visible:
            return
        self.on_draw(surface, font_manager)
        for child in self.children:
            child.draw(surface, font_manager)
    
    def on_draw(self, surface: pygame.Surface, font_manager):
        pass

class Panel(UIElement):
    def __init__(self, x: int = 0, y: int = 0, width: int = 0, height: int = 0,
                 bg_color: Tuple = COLORS['ui_bg'], border_color: Tuple = COLORS['ui_border'],
                 border_width: int = 2, corner_radius: int = 4, **kwargs):
        super().__init__(x, y, width, height, **kwargs)
        self.bg_color = bg_color
        self.border_color = border_color
        self.border_width = border_width
        self.corner_radius = corner_radius
    
    def on_draw(self, surface: pygame.Surface, font_manager):
        rect = self.get_absolute_rect()
        # Draw background
        if self.bg_color:
            if len(self.bg_color) == 4:
                # Alpha blending
                bg_surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
                pygame.draw.rect(bg_surf, self.bg_color, (0, 0, rect.width, rect.height), 
                               border_radius=self.corner_radius)
                surface.blit(bg_surf, rect.topleft)
            else:
                pygame.draw.rect(surface, self.bg_color, rect, border_radius=self.corner_radius)
        # Draw border
        if self.border_color and self.border_width > 0:
            pygame.draw.rect(surface, self.border_color, rect, self.border_width, 
                           border_radius=self.corner_radius)

class Label(UIElement):
    def __init__(self, text: str = "", x: int = 0, y: int = 0,
                 font_size: int = 16, color: Tuple = COLORS['text_white'],
                 align: str = "left", **kwargs):
        super().__init__(x, y, 0, 0, **kwargs)
        self.text = text
        self.font_size = font_size
        self.color = color
        self.align = align
        self.shadow = False
        self.shadow_color = (0, 0, 0, 128)
        self.shadow_offset = (1, 1)
    
    def on_draw(self, surface: pygame.Surface, font_manager):
        font = font_manager.get_font(self.font_size)
        rect = self.get_absolute_rect()
        
        # Calculate text position based on alignment
        text_surf = font.render(self.text, True, self.color)
        text_rect = text_surf.get_rect()
        
        if self.align == "center":
            text_rect.centerx = rect.centerx
        elif self.align == "right":
            text_rect.right = rect.right
        else:
            text_rect.left = rect.left
        text_rect.centery = rect.centery
        
        # Draw shadow
        if self.shadow:
            shadow_surf = font.render(self.text, True, self.shadow_color[:3])
            surface.blit(shadow_surf, (text_rect.x + self.shadow_offset[0], 
                                       text_rect.y + self.shadow_offset[1]))
        
        surface.blit(text_surf, text_rect)

class Button(UIElement):
    def __init__(self, text: str = "", x: int = 0, y: int = 0, width: int = 120, height: int = 36,
                 font_size: int = 16, callback: Optional[Callable] = None,
                 bg_color: Tuple = COLORS['ui_bg'], hover_color: Tuple = COLORS['ui_highlight'],
                 text_color: Tuple = COLORS['text_white'], border_color: Tuple = COLORS['ui_border'],
                 disabled_color: Tuple = (80, 80, 80), **kwargs):
        super().__init__(x, y, width, height, **kwargs)
        self.text = text
        self.font_size = font_size
        self.callback = callback
        self.bg_color = bg_color
        self.hover_color = hover_color
        self.text_color = text_color
        self.border_color = border_color
        self.disabled_color = disabled_color
        self.hovered = False
        self.pressed = False
        self.corner_radius = 4
    
    def on_event(self, event: pygame.event.Event) -> bool:
        if not self.enabled:
            return False
        
        rect = self.get_absolute_rect()
        
        if event.type == pygame.MOUSEMOTION:
            self.hovered = rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if rect.collidepoint(event.pos):
                self.pressed = True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.pressed and rect.collidepoint(event.pos) and self.callback:
                self.callback()
            self.pressed = False
        return self.hovered or self.pressed
    
    def on_draw(self, surface: pygame.Surface, font_manager):
        rect = self.get_absolute_rect()
        
        # Determine color
        if not self.enabled:
            color = self.disabled_color
        elif self.pressed:
            color = tuple(min(255, c + 20) for c in self.hover_color)
        elif self.hovered:
            color = self.hover_color
        else:
            color = self.bg_color
        
        # Draw button background
        pygame.draw.rect(surface, color, rect, border_radius=self.corner_radius)
        pygame.draw.rect(surface, self.border_color, rect, 2, border_radius=self.corner_radius)
        
        # Draw text
        font = font_manager.get_font(self.font_size)
        text_surf = font.render(self.text, True, 
                               self.disabled_color if not self.enabled else self.text_color)
        text_rect = text_surf.get_rect(center=rect.center)
        surface.blit(text_surf, text_rect)

class ProgressBar(UIElement):
    def __init__(self, x: int = 0, y: int = 0, width: int = 200, height: int = 20,
                 value: float = 100, max_value: float = 100,
                 bg_color: Tuple = (40, 40, 60), fill_color: Tuple = COLORS['health_high'],
                 border_color: Tuple = COLORS['ui_border'], show_text: bool = True,
                 font_size: int = 12, text_color: Tuple = COLORS['text_white'], **kwargs):
        super().__init__(x, y, width, height, **kwargs)
        self.value = value
        self.max_value = max_value
        self.bg_color = bg_color
        self.fill_color = fill_color
        self.border_color = border_color
        self.show_text = show_text
        self.font_size = font_size
        self.text_color = text_color
        self.corner_radius = 3
    
    def on_draw(self, surface: pygame.Surface, font_manager):
        rect = self.get_absolute_rect()
        ratio = max(0, min(1, self.value / self.max_value)) if self.max_value > 0 else 0
        
        # Background
        pygame.draw.rect(surface, self.bg_color, rect, border_radius=self.corner_radius)
        
        # Fill
        if ratio > 0:
            fill_rect = pygame.Rect(rect.x, rect.y, int(rect.width * ratio), rect.height)
            # Color based on ratio
            if ratio > 0.6:
                color = COLORS['health_high']
            elif ratio > 0.3:
                color = COLORS['health_mid']
            else:
                color = COLORS['health_low']
            pygame.draw.rect(surface, color, fill_rect, border_radius=self.corner_radius)
        
        # Border
        pygame.draw.rect(surface, self.border_color, rect, 1, border_radius=self.corner_radius)
        
        # Text
        if self.show_text:
            font = font_manager.get_font(self.font_size)
            text = f"{int(self.value)}/{int(self.max_value)}"
            text_surf = font.render(text, True, self.text_color)
            text_rect = text_surf.get_rect(center=rect.center)
            surface.blit(text_surf, text_rect)

class InventorySlot(UIElement):
    def __init__(self, x: int = 0, y: int = 0, size: int = 48, slot_index: int = -1,
                 inventory: Optional[Inventory] = None, **kwargs):
        super().__init__(x, y, size, size, **kwargs)
        self.slot_index = slot_index
        self.inventory = inventory
        self.item_stack: Optional[ItemStack] = None
        self.hovered = False
        self.selected = False
        self.dragging = False
        self.corner_radius = 4
        self.callback: Optional[Callable] = None
    
    def update_item(self):
        if self.inventory and 0 <= self.slot_index < len(self.inventory.slots):
            self.item_stack = self.inventory.slots[self.slot_index]
    
    def on_event(self, event: pygame.event.Event) -> bool:
        if not self.enabled:
            return False
        
        rect = self.get_absolute_rect()
        
        if event.type == pygame.MOUSEMOTION:
            self.hovered = rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if rect.collidepoint(event.pos) and self.item_stack:
                self.dragging = True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.dragging and rect.collidepoint(event.pos):
                self.selected = not self.selected
                if self.callback:
                    self.callback(self.slot_index, self.item_stack)
            self.dragging = False
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
            if rect.collidepoint(event.pos) and self.item_stack:
                # Right click - use item
                if self.callback:
                    self.callback(self.slot_index, self.item_stack, right_click=True)
        return self.hovered or self.dragging
    
    def on_draw(self, surface: pygame.Surface, font_manager):
        rect = self.get_absolute_rect()
        self.update_item()
        
        # Background
        bg_color = COLORS['ui_bg']
        if self.selected:
            bg_color = tuple(min(255, c + 40) for c in COLORS['ui_highlight'][:3])
        elif self.hovered:
            bg_color = tuple(min(255, c + 20) for c in COLORS['ui_bg'][:3])
        
        pygame.draw.rect(surface, bg_color, rect, border_radius=self.corner_radius)
        
        border_color = COLORS['ui_highlight'] if self.selected else COLORS['ui_border']
        pygame.draw.rect(surface, border_color, rect, 2 if self.selected else 1, 
                        border_radius=self.corner_radius)
        
        # Draw item
        if self.item_stack:
            # Draw item icon (placeholder - colored rect for now)
            item_data = self.item_stack.item_data
            rarity = item_data.get('rarity', 'common')
            rarity_colors = {
                'common': (150, 150, 150),
                'uncommon': (80, 200, 80),
                'rare': (80, 150, 255),
                'legendary': (255, 215, 0),
            }
            icon_color = rarity_colors.get(rarity, (150, 150, 150))
            
            icon_rect = pygame.Rect(rect.x + 4, rect.y + 4, rect.width - 8, rect.height - 8)
            pygame.draw.rect(surface, icon_color, icon_rect, border_radius=2)
            
            # Item count
            if self.item_stack.count > 1:
                font = font_manager.get_font(10)
                count_text = font.render(str(self.item_stack.count), True, COLORS['text_white'])
                count_rect = count_text.get_rect(bottomright=(rect.right - 2, rect.bottom - 2))
                surface.blit(count_text, count_rect)
            
            # Durability bar
            if self.item_stack.durability is not None:
                item_data = self.item_stack.item_data
                max_dur = item_data.get('durability', 100)
                ratio = self.item_stack.durability / max_dur
                if ratio < 1.0:
                    bar_rect = pygame.Rect(rect.x + 2, rect.bottom - 6, 
                                         int((rect.width - 4) * ratio), 4)
                    color = COLORS['health_high'] if ratio > 0.5 else COLORS['health_mid'] if ratio > 0.25 else COLORS['health_low']
                    pygame.draw.rect(surface, color, bar_rect)
        
        # Drag preview
        if self.dragging and self.item_stack:
            mouse_pos = pygame.mouse.get_pos()
            drag_rect = pygame.Rect(mouse_pos[0] - 16, mouse_pos[1] - 16, 32, 32)
            pygame.draw.rect(surface, icon_color, drag_rect, border_radius=2)

class Tooltip(UIElement):
    def __init__(self, **kwargs):
        super().__init__(0, 0, 0, 0, **kwargs)
        self.item_stack: Optional[ItemStack] = None
        self.text = ""
        self.padding = 8
        self.max_width = 300
    
    def set_item(self, item_stack: Optional[ItemStack]):
        self.item_stack = item_stack
        if item_stack:
            self.text = self._format_item_text(item_stack)
        else:
            self.text = ""
    
    def set_text(self, text: str):
        self.text = text
        self.item_stack = None
    
    def _format_item_text(self, item: ItemStack) -> str:
        lines = [item.name]
        item_data = item.item_data
        
        if item.item_type in ('food', 'water'):
            effects = []
            if item_data.get('hunger', 0) != 0:
                sign = '+' if item_data['hunger'] > 0 else ''
                effects.append(f"Hunger: {sign}{item_data['hunger']}")
            if item_data.get('thirst', 0) != 0:
                sign = '+' if item_data['thirst'] > 0 else ''
                effects.append(f"Thirst: {sign}{item_data['thirst']}")
            if item_data.get('health', 0) != 0:
                sign = '+' if item_data['health'] > 0 else ''
                effects.append(f"Health: {sign}{item_data['health']}")
            if item_data.get('sanity', 0) != 0:
                sign = '+' if item_data['sanity'] > 0 else ''
                effects.append(f"Sanity: {sign}{item_data['sanity']}")
            if effects:
                lines.append(" | ".join(effects))
        
        lines.append(item.description)
        
        if item.durability is not None:
            max_dur = item_data.get('durability', 100)
            lines.append(f"Durability: {item.durability}/{max_dur}")
        
        return "\n".join(lines)
    
    def on_draw(self, surface: pygame.Surface, font_manager):
        if not self.text:
            return
        
        font = font_manager.get_font(12)
        lines = self.text.split('\n')
        
        # Calculate dimensions
        line_height = font.get_linesize()
        max_line_width = max(font.size(line)[0] for line in lines)
        width = min(max_line_width + self.padding * 2, self.max_width + self.padding * 2)
        height = len(lines) * line_height + self.padding * 2
        
        # Position near mouse
        mouse_pos = pygame.mouse.get_pos()
        x = mouse_pos[0] + 16
        y = mouse_pos[1] + 16
        
        # Keep on screen
        if x + width > SCREEN_WIDTH:
            x = SCREEN_WIDTH - width - 8
        if y + height > SCREEN_HEIGHT:
            y = SCREEN_HEIGHT - height - 8
        
        self.rect = pygame.Rect(x, y, width, height)
        
        # Draw background
        rect = self.get_absolute_rect()
        bg_surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
        bg_surf.fill((20, 20, 40, 230))
        surface.blit(bg_surf, rect.topleft)
        pygame.draw.rect(surface, COLORS['ui_border'], rect, 1)
        
        # Draw text
        for i, line in enumerate(lines):
            text_surf = font.render(line, True, COLORS['text_white'])
            surface.blit(text_surf, (rect.x + self.padding, rect.y + self.padding + i * line_height))

class FontManager:
    def __init__(self):
        self.fonts: Dict[int, pygame.font.Font] = {}
        self.font_path = None
        self._init_fonts()
    
    def _init_fonts(self):
        # Try to find a good pixel font
        font_dirs = [
            '/usr/share/fonts/truetype/dejavu/',
            '/usr/share/fonts/TTF/',
            '/usr/share/fonts/',
            os.path.join(os.path.dirname(os.path.dirname(__file__)), 'assets', 'fonts'),
        ]
        
        font_files = [
            'DejaVuSansMono.ttf',
            'DejaVuSans.ttf',
            'LiberationMono-Regular.ttf',
            'FreeMono.ttf',
        ]
        
        for font_dir in font_dirs:
            for font_file in font_files:
                path = os.path.join(font_dir, font_file)
                if os.path.exists(path):
                    self.font_path = path
                    return
        
        # Fallback to system default
        self.font_path = None
    
    def get_font(self, size: int) -> pygame.font.Font:
        if size not in self.fonts:
            if self.font_path:
                self.fonts[size] = pygame.font.Font(self.font_path, size)
            else:
                self.fonts[size] = pygame.font.SysFont('monospace', size)
        return self.fonts[size]

class UIManager:
    def __init__(self, game: Game):
        self.game = game
        self.font_manager = FontManager()
        self.root = UIElement(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT)
        self.tooltip = Tooltip()
        self.root.add_child(self.tooltip)
        self.focused_element: Optional[UIElement] = None
        self.hovered_element: Optional[UIElement] = None
        
        # Build UI for each game state
        self._build_menu_ui()
        self._build_hud_ui()
        self._build_inventory_ui()
        self._build_crafting_ui()
        self._build_event_ui()
        self._build_game_over_ui()
        self._build_victory_ui()
        self._build_settings_ui()
        self._build_pause_ui()
        
        # Current UI panels by state
        self.state_panels: Dict[GameState, UIElement] = {
            GameState.MENU: self.menu_panel,
            GameState.PLAYING: self.hud_panel,
            GameState.INVENTORY: self.inventory_panel,
            GameState.CRAFTING: self.crafting_panel,
            GameState.EVENT: self.event_panel,
            GameState.GAME_OVER: self.game_over_panel,
            GameState.VICTORY: self.victory_panel,
            GameState.SETTINGS: self.settings_panel,
            GameState.PAUSED: self.pause_panel,
        }
        
        # Show only menu initially
        self._show_state(GameState.MENU)
    
    def _show_state(self, state: GameState):
        for s, panel in self.state_panels.items():
            panel.visible = (s == state)
    
    def set_state(self, state: GameState):
        self.game.state = state
        self._show_state(state)
    
    def handle_event(self, event: pygame.event.Event):
        self.root.handle_event(event)
    
    def update(self, dt: float):
        self.root.update(dt)
        
        # Update tooltip position
        if self.tooltip.visible:
            pass  # Tooltip draws itself at mouse position
    
    def draw(self, surface: pygame.Surface):
        self.root.draw(surface, self.font_manager)
    
    def _build_menu_ui(self):
        self.menu_panel = Panel(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, 
                               bg_color=COLORS['bg_dark'], border_width=0)
        self.root.add_child(self.menu_panel)
        
        # Title
        title = Label("DON'T SLEEP WITH THE FISHES", 
                     SCREEN_WIDTH // 2, 150, font_size=48, 
                     color=COLORS['text_yellow'], align="center")
        self.menu_panel.add_child(title)
        
        subtitle = Label("A 2D Pixel Survival Experience",
                        SCREEN_WIDTH // 2, 210, font_size=18,
                        color=COLORS['text_gray'], align="center")
        self.menu_panel.add_child(subtitle)
        
        # Version
        version = Label("BETA v0.1.0", SCREEN_WIDTH // 2, 240, font_size=14,
                       color=COLORS['text_blue'], align="center")
        self.menu_panel.add_child(version)
        
        # Menu buttons
        button_data = [
            ("NEW GAME", lambda: self._start_new_game()),
            ("CONTINUE", lambda: self._continue_game()),
            ("SETTINGS", lambda: self.set_state(GameState.SETTINGS)),
            ("QUIT", lambda: setattr(self.game, 'running', False)),
        ]
        
        for i, (text, callback) in enumerate(button_data):
            btn = Button(text, SCREEN_WIDTH // 2 - 120, 320 + i * 60, 240, 48,
                        font_size=20, callback=callback)
            self.menu_panel.add_child(btn)
        
        # Credits
        credits = Label("Based on the original game by the indie dev team\n2D Pixel Remake - Beta Version",
                       SCREEN_WIDTH // 2, SCREEN_HEIGHT - 80, font_size=12,
                       color=COLORS['text_gray'], align="center")
        self.menu_panel.add_child(credits)
    
    def _start_new_game(self):
        self.game.player = Player()
        self.game.time_manager = TimeManager()
        self.game.event_manager = EventManager(self.game)
        self.game.message_log = []
        self.game.add_message("Welcome to Don't Sleep With The Fishes!", COLORS['text_yellow'])
        self.game.add_message("Survive the ocean. Manage resources. Escape.", COLORS['text_gray'])
        self.set_state(GameState.PLAYING)
    
    def _continue_game(self):
        if self.game.load_game(0):
            self.game.add_message("Game loaded!", COLORS['text_green'])
            self.set_state(GameState.PLAYING)
        else:
            self.game.add_message("No save found!", COLORS['text_red'])
    
    def _build_hud_ui(self):
        self.hud_panel = Panel(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, 
                              bg_color=(0, 0, 0, 0), border_width=0)
        self.root.add_child(self.hud_panel)
        
        # Top bar - Day/Time
        top_bar = Panel(10, 10, 300, 50, bg_color=COLORS['ui_bg'])
        self.hud_panel.add_child(top_bar)
        
        self.day_label = Label("", 20, 15, font_size=16, color=COLORS['text_yellow'])
        top_bar.add_child(self.day_label)
        
        self.time_label = Label("", 20, 35, font_size=14, color=COLORS['text_gray'])
        top_bar.add_child(self.time_label)
        
        # Stats panel - left side
        stats_panel = Panel(10, 70, 220, 380, bg_color=COLORS['ui_bg'])
        self.hud_panel.add_child(stats_panel)
        
        stats_title = Label("VITALS", 20, 80, font_size=14, color=COLORS['text_yellow'])
        stats_panel.add_child(stats_title)
        
        self.stat_bars = {}
        stats_info = [
            ('health', 'HEALTH', COLORS['health_high']),
            ('hunger', 'HUNGER', COLORS['food_orange']),
            ('thirst', 'THIRST', COLORS['water_blue']),
            ('sanity', 'SANITY', COLORS['text_blue']),
            ('energy', 'ENERGY', COLORS['text_yellow']),
        ]
        
        for i, (stat_id, label, color) in enumerate(stats_info):
            y = 110 + i * 70
            lbl = Label(label, 20, y, font_size=12, color=COLORS['text_gray'])
            stats_panel.add_child(lbl)
            
            bar = ProgressBar(20, y + 20, 180, 18, value=100, max_value=100,
                             fill_color=color, font_size=10)
            self.stat_bars[stat_id] = bar
            stats_panel.add_child(bar)
            
            # Critical indicator
            crit = Label("⚠", 210, y + 20, font_size=14, color=COLORS['text_red'])
            crit.visible = False
            setattr(self, f'{stat_id}_crit', crit)
            stats_panel.add_child(crit)
        
        # Raft HP
        raft_y = 110 + 5 * 70
        raft_lbl = Label("RAFT", 20, raft_y, font_size=12, color=COLORS['text_gray'])
        stats_panel.add_child(raft_lbl)
        
        self.raft_bar = ProgressBar(20, raft_y + 20, 180, 18, value=100, max_value=100,
                                   fill_color=COLORS['wood_brown'], font_size=10)
        stats_panel.add_child(self.raft_bar)
        
        # Action buttons - right side
        action_panel = Panel(SCREEN_WIDTH - 210, 70, 200, 400, bg_color=COLORS['ui_bg'])
        self.hud_panel.add_child(action_panel)
        
        actions_title = Label("ACTIONS", SCREEN_WIDTH - 200, 80, font_size=14, color=COLORS['text_yellow'])
        action_panel.add_child(actions_title)
        
        action_buttons = [
            ("FISH (F)", lambda: self._do_fish()),
            ("COLLECT WATER (W)", lambda: self._do_collect_water()),
            ("PURIFY WATER (P)", lambda: self._do_purify_water()),
            ("SLEEP (S)", lambda: self._do_sleep()),
            ("CRAFT (C)", lambda: self.set_state(GameState.CRAFTING)),
            ("INVENTORY (I)", lambda: self.set_state(GameState.INVENTORY)),
            ("RAFT UPGRADES (U)", lambda: self._show_raft_upgrades()),
            ("SAVE (F5)", lambda: self._quick_save()),
        ]
        
        for i, (text, callback) in enumerate(action_buttons):
            btn = Button(text, SCREEN_WIDTH - 200, 110 + i * 45, 180, 36,
                        font_size=13, callback=callback)
            action_panel.add_child(btn)
        
        # Message log - bottom
        msg_panel = Panel(10, SCREEN_HEIGHT - 160, SCREEN_WIDTH - 20, 150, bg_color=COLORS['ui_bg'])
        self.hud_panel.add_child(msg_panel)
        self.message_log_panel = msg_panel
        self.message_labels = []
        
        # Quick stats - bottom right
        quick_panel = Panel(SCREEN_WIDTH - 210, SCREEN_HEIGHT - 100, 200, 90, bg_color=COLORS['ui_bg'])
        self.hud_panel.add_child(quick_panel)
        
        self.fish_count_label = Label("Fish: 0", SCREEN_WIDTH - 200, SCREEN_HEIGHT - 95, 
                                     font_size=12, color=COLORS['text_white'])
        quick_panel.add_child(self.fish_count_label)
        
        self.water_count_label = Label("Water: 0", SCREEN_WIDTH - 200, SCREEN_HEIGHT - 75,
                                      font_size=12, color=COLORS['text_white'])
        quick_panel.add_child(self.water_count_label)
        
        self.day_count_label = Label("Day: 1", SCREEN_WIDTH - 200, SCREEN_HEIGHT - 55,
                                    font_size=12, color=COLORS['text_yellow'])
        quick_panel.add_child(self.day_count_label)
    
    def _do_fish(self):
        if self.game.state == GameState.PLAYING:
            result = self.game.go_fishing()
            if result['success']:
                self.game.add_message(f"Caught fish! Chance: {int(result['chance']*100)}%", COLORS['text_green'])
            else:
                self.game.add_message("No luck fishing...", COLORS['text_gray'])
    
    def _do_collect_water(self):
        if self.game.state == GameState.PLAYING:
            result = self.game.collect_water()
            if result['success']:
                self.game.add_message(f"Collected {result['water_collected']} salt water", COLORS['text_blue'])
            else:
                self.game.add_message(result['reason'], COLORS['text_red'])
    
    def _do_purify_water(self):
        if self.game.state == GameState.PLAYING:
            result = self.game.purify_water()
            if result['success']:
                self.game.add_message("Water purified!", COLORS['text_green'])
            else:
                self.game.add_message(result['reason'], COLORS['text_red'])
    
    def _do_sleep(self):
        if self.game.state == GameState.PLAYING:
            self.set_state(GameState.SLEEPING)
    
    def _show_raft_upgrades(self):
        # TODO: Show raft upgrade panel
        self.game.add_message("Raft upgrades coming soon!", COLORS['text_blue'])
    
    def _quick_save(self):
        if self.game.save_game(0):
            self.game.add_message("Game saved!", COLORS['text_green'])
        else:
            self.game.add_message("Save failed!", COLORS['text_red'])
    
    def _build_inventory_ui(self):
        self.inventory_panel = Panel(50, 50, SCREEN_WIDTH - 100, SCREEN_HEIGHT - 100,
                                    bg_color=COLORS['ui_bg'], border_color=COLORS['ui_highlight'], border_width=3)
        self.inventory_panel.visible = False
        self.root.add_child(self.inventory_panel)
        
        # Title
        title = Label("INVENTORY", SCREEN_WIDTH // 2, 70, font_size=24,
                     color=COLORS['text_yellow'], align="center")
        self.inventory_panel.add_child(title)
        
        # Close button
        close_btn = Button("✕", SCREEN_WIDTH - 70, 70, 40, 40, font_size=18,
                          callback=lambda: self.set_state(GameState.PLAYING),
                          bg_color=COLORS['text_red'])
        self.inventory_panel.add_child(close_btn)
        
        # Grid
        self.inv_slots = []
        cols = 8
        rows = 5
        slot_size = 56
        start_x = (SCREEN_WIDTH - cols * (slot_size + 8)) // 2
        start_y = 130
        
        for row in range(rows):
            for col in range(cols):
                idx = row * cols + col
                if idx >= MAX_INVENTORY_SLOTS:
                    break
                x = start_x + col * (slot_size + 8)
                y = start_y + row * (slot_size + 8)
                slot = InventorySlot(x, y, slot_size, idx, 
                                    inventory=self.game.player.inventory)
                self.inv_slots.append(slot)
                self.inventory_panel.add_child(slot)
        
        # Item detail panel
        self.inv_detail_panel = Panel(start_x, start_y + rows * (slot_size + 8) + 20,
                                     cols * (slot_size + 8) - 8, 120, bg_color=COLORS['ui_bg'])
        self.inventory_panel.add_child(self.inv_detail_panel)
        
        self.inv_detail_label = Label("", start_x + 10, start_y + rows * (slot_size + 8) + 30,
                                     font_size=14, color=COLORS['text_white'])
        self.inv_detail_panel.add_child(self.inv_detail_label)
    
    def _build_crafting_ui(self):
        self.crafting_panel = Panel(50, 30, SCREEN_WIDTH - 100, SCREEN_HEIGHT - 60,
                                   bg_color=COLORS['ui_bg'], border_color=COLORS['ui_highlight'], border_width=3)
        self.crafting_panel.visible = False
        self.root.add_child(self.crafting_panel)
        
        title = Label("CRAFTING", SCREEN_WIDTH // 2, 50, font_size=24,
                     color=COLORS['text_yellow'], align="center")
        self.crafting_panel.add_child(title)
        
        close_btn = Button("✕", SCREEN_WIDTH - 70, 50, 40, 40, font_size=18,
                          callback=lambda: self.set_state(GameState.PLAYING),
                          bg_color=COLORS['text_red'])
        self.crafting_panel.add_child(close_btn)
        
        # Recipe list - left side
        self.recipe_list_panel = Panel(60, 100, 400, SCREEN_HEIGHT - 200, bg_color=COLORS['ui_bg'])
        self.crafting_panel.add_child(self.recipe_list_panel)
        
        # Recipe detail - right side
        self.recipe_detail_panel = Panel(480, 100, SCREEN_WIDTH - 560, SCREEN_HEIGHT - 200, 
                                        bg_color=COLORS['ui_bg'])
        self.crafting_panel.add_child(self.recipe_detail_panel)
        
        self._refresh_crafting_list()
    
    def _refresh_crafting_list(self):
        # Clear existing recipe buttons
        for child in list(self.recipe_list_panel.children):
            if isinstance(child, Button):
                self.recipe_list_panel.remove_child(child)
        
        y = 10
        for recipe_id, recipe in CRAFTING_RECIPES.items():
            can_craft = self.game.player.can_craft(recipe_id)
            item_name = ITEMS.get(recipe_id, {}).get('name', recipe_id)
            
            btn = Button(f"{'✓' if can_craft else '✗'} {item_name}", 20, y, 360, 36,
                        font_size=14,
                        callback=lambda rid=recipe_id: self._select_recipe(rid),
                        bg_color=COLORS['ui_bg'] if can_craft else (40, 40, 40),
                        text_color=COLORS['text_white'] if can_craft else COLORS['text_gray'])
            self.recipe_list_panel.add_child(btn)
            y += 40
    
    def _select_recipe(self, recipe_id: str):
        # Show recipe details
        for child in list(self.recipe_detail_panel.children):
            self.recipe_detail_panel.remove_child(child)
        
        recipe = CRAFTING_RECIPES[recipe_id]
        item_data = ITEMS.get(recipe_id, {})
        
        y = 10
        title = Label(item_data.get('name', recipe_id), 10, y, font_size=18, color=COLORS['text_yellow'])
        self.recipe_detail_panel.add_child(title)
        y += 30
        
        desc = Label(item_data.get('description', ''), 10, y, font_size=12, color=COLORS['text_gray'])
        self.recipe_detail_panel.add_child(desc)
        y += 40
        
        # Ingredients
        ing_title = Label("INGREDIENTS:", 10, y, font_size=14, color=COLORS['text_white'])
        self.recipe_detail_panel.add_child(ing_title)
        y += 25
        
        for ing_id, count in recipe.get('ingredients', {}).items():
            ing_data = ITEMS.get(ing_id, {})
            has = self.game.player.inventory.has_item(ing_id, count)
            color = COLORS['text_green'] if has else COLORS['text_red']
            ing_label = Label(f"  {count}x {ing_data.get('name', ing_id)}", 10, y, font_size=12, color=color)
            self.recipe_detail_panel.add_child(ing_label)
            y += 20
        
        y += 10
        # Costs
        cost_title = Label("COSTS:", 10, y, font_size=14, color=COLORS['text_white'])
        self.recipe_detail_panel.add_child(cost_title)
        y += 25
        
        time_cost = recipe.get('time_cost', 0)
        energy_cost = recipe.get('energy_cost', 0)
        
        cost1 = Label(f"  Time: {time_cost} hour{'s' if time_cost != 1 else ''}", 10, y, font_size=12, color=COLORS['text_white'])
        self.recipe_detail_panel.add_child(cost1)
        y += 20
        
        cost2 = Label(f"  Energy: {energy_cost}", 10, y, font_size=12, color=COLORS['text_white'])
        self.recipe_detail_panel.add_child(cost2)
        y += 30
        
        # Craft button
        can_craft = self.game.player.can_craft(recipe_id)
        craft_btn = Label("PRESS ENTER TO CRAFT" if can_craft else "MISSING INGREDIENTS", 
                         10, y, font_size=14, 
                         color=COLORS['text_green'] if can_craft else COLORS['text_red'])
        self.recipe_detail_panel.add_child(craft_btn)
        
        self.selected_recipe = recipe_id
    
    def _build_event_ui(self):
        self.event_panel = Panel(SCREEN_WIDTH // 2 - 300, SCREEN_HEIGHT // 2 - 200, 600, 400,
                                bg_color=COLORS['bg_night'], border_color=COLORS['ui_highlight'], border_width=3)
        self.event_panel.visible = False
        self.root.add_child(self.event_panel)
        
        self.event_title = Label("", SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 180, 
                                font_size=24, color=COLORS['text_yellow'], align="center")
        self.event_panel.add_child(self.event_title)
        
        self.event_text = Label("", SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 120,
                               font_size=16, color=COLORS['text_white'], align="center")
        self.event_panel.add_child(self.event_text)
        
        self.event_buttons = []
        for i in range(4):
            btn = Button("", SCREEN_WIDTH // 2 - 250, SCREEN_HEIGHT // 2 - 20 + i * 60, 500, 50,
                        font_size=16, callback=lambda idx=i: self._resolve_event(idx))
            btn.visible = False
            self.event_buttons.append(btn)
            self.event_panel.add_child(btn)
    
    def show_event(self, event_data: Dict):
        self.event_title.text = event_data.get('name', 'EVENT')
        self.event_text.text = event_data.get('text', '')
        
        choices = event_data.get('choices', [])
        for i, btn in enumerate(self.event_buttons):
            if i < len(choices):
                btn.text = choices[i].get('text', '')
                btn.visible = True
                btn.enabled = True
                # Check requirements
                req = choices[i].get('require')
                if req:
                    if isinstance(req, str):
                        if not self.game.player.inventory.has_item(req):
                            btn.enabled = False
                            btn.text += f" (Need {ITEMS[req]['name']})"
                    elif isinstance(req, dict):
                        for item_id, count in req.items():
                            if not self.game.player.inventory.has_item(item_id, count):
                                btn.enabled = False
                                btn.text += f" (Need {count}x {ITEMS[item_id]['name']})"
            else:
                btn.visible = False
        
        self.set_state(GameState.EVENT)
    
    def _resolve_event(self, choice_index: int):
        result = self.game.event_manager.resolve_choice(choice_index)
        
        # Show result message
        if result.get('effects', {}).get('failed'):
            self.game.add_message(result['effects']['failed'], COLORS['text_red'])
        else:
            effects = result.get('effects', {})
            msg_parts = []
            for key, value in effects.items():
                if key in ['hunger', 'thirst', 'health', 'sanity', 'energy']:
                    sign = '+' if value > 0 else ''
                    msg_parts.append(f"{key.capitalize()}: {sign}{value}")
                elif key == 'time':
                    msg_parts.append(f"Time passed: {value}h")
                elif key in ITEMS:
                    if value > 0:
                        msg_parts.append(f"Got {value}x {ITEMS[key]['name']}")
                    else:
                        msg_parts.append(f"Lost {abs(value)}x {ITEMS[key]['name']}")
                elif key == 'rescued':
                    self.game.victory(rescue=True)
                    return
                elif key == 'escaped':
                    self.game.victory(escape=True)
                    return
            
            if msg_parts:
                self.game.add_message(" | ".join(msg_parts), COLORS['text_green'])
        
        self.set_state(GameState.PLAYING)
    
    def _build_game_over_ui(self):
        self.game_over_panel = Panel(SCREEN_WIDTH // 2 - 250, SCREEN_HEIGHT // 2 - 150, 500, 300,
                                    bg_color=COLORS['bg_night'], border_color=COLORS['text_red'], border_width=3)
        self.game_over_panel.visible = False
        self.root.add_child(self.game_over_panel)
        
        title = Label("GAME OVER", SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 120,
                     font_size=36, color=COLORS['text_red'], align="center")
        self.game_over_panel.add_child(title)
        
        self.death_reason_label = Label("", SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 60,
                                       font_size=18, color=COLORS['text_white'], align="center")
        self.game_over_panel.add_child(self.death_reason_label)
        
        self.survival_stats_label = Label("", SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 20,
                                         font_size=14, color=COLORS['text_gray'], align="center")
        self.game_over_panel.add_child(self.survival_stats_label)
        
        btn1 = Button("TRY AGAIN", SCREEN_WIDTH // 2 - 120, SCREEN_HEIGHT // 2 + 40, 240, 48,
                     font_size=20, callback=lambda: self._start_new_game())
        self.game_over_panel.add_child(btn1)
        
        btn2 = Button("MAIN MENU", SCREEN_WIDTH // 2 - 120, SCREEN_HEIGHT // 2 + 100, 240, 48,
                     font_size=18, callback=lambda: self.set_state(GameState.MENU))
        self.game_over_panel.add_child(btn2)
    
    def show_game_over(self, reason: str):
        reason_text = {
            'health_depleted': 'You died of injuries...',
            'hunger_depleted': 'You starved to death...',
            'thirst_depleted': 'You died of dehydration...',
            'sanity_depleted': 'Your mind shattered...',
            'energy_depleted': 'You collapsed from exhaustion...',
            'raft_destroyed': 'Your raft was destroyed by the sea...',
        }.get(reason, 'You perished in the ocean...')
        
        self.death_reason_label.text = reason_text
        
        player = self.game.player
        stats_text = f"Days Survived: {player.days_survived} | Fish Caught: {player.total_fish_caught} | Items Crafted: {player.total_crafted}"
        self.survival_stats_label.text = stats_text
        
        self.set_state(GameState.GAME_OVER)
    
    def _build_victory_ui(self):
        self.victory_panel = Panel(SCREEN_WIDTH // 2 - 300, SCREEN_HEIGHT // 2 - 200, 600, 400,
                                  bg_color=COLORS['bg_dark'], border_color=COLORS['special_gold'], border_width=3)
        self.victory_panel.visible = False
        self.root.add_child(self.victory_panel)
        
        self.victory_title = Label("", SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 160,
                                  font_size=36, color=COLORS['special_gold'], align="center")
        self.victory_panel.add_child(self.victory_title)
        
        self.victory_text = Label("", SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 80,
                                 font_size=18, color=COLORS['text_white'], align="center")
        self.victory_panel.add_child(self.victory_text)
        
        self.victory_stats = Label("", SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 20,
                                  font_size=14, color=COLORS['text_gray'], align="center")
        self.victory_panel.add_child(self.victory_stats)
        
        btn1 = Button("PLAY AGAIN", SCREEN_WIDTH // 2 - 120, SCREEN_HEIGHT // 2 + 60, 240, 48,
                     font_size=20, callback=lambda: self._start_new_game())
        self.victory_panel.add_child(btn1)
        
        btn2 = Button("MAIN MENU", SCREEN_WIDTH // 2 - 120, SCREEN_HEIGHT // 2 + 120, 240, 48,
                     font_size=18, callback=lambda: self.set_state(GameState.MENU))
        self.victory_panel.add_child(btn2)
    
    def show_victory(self, victory_type: str):
        if victory_type == 'true_ending':
            self.victory_title.text = "TRUE ENDING ACHIEVED"
            self.victory_text.text = "You uncovered the truth and escaped the cycle!"
        elif victory_type in ('rescue', 'rescue_signal', 'rescue_flare', 'rescue_radio'):
            self.victory_title.text = "RESCUED!"
            self.victory_text.text = "A ship spotted your signal. You're saved!"
        elif victory_type == 'escape':
            self.victory_title.text = "ESCAPED!"
            self.victory_text.text = "You reached land through sheer will!"
        else:
            self.victory_title.text = "VICTORY!"
            self.victory_text.text = "You survived the ocean!"
        
        player = self.game.player
        stats_text = f"Days: {player.days_survived} | Fish: {player.total_fish_caught} | Crafted: {player.total_crafted} | True Ending: {'YES' if player.true_ending_unlocked else 'NO'}"
        self.victory_stats.text = stats_text
        
        self.set_state(GameState.VICTORY)
    
    def _build_settings_ui(self):
        self.settings_panel = Panel(SCREEN_WIDTH // 2 - 250, SCREEN_HEIGHT // 2 - 200, 500, 400,
                                   bg_color=COLORS['ui_bg'], border_color=COLORS['ui_highlight'], border_width=2)
        self.settings_panel.visible = False
        self.root.add_child(self.settings_panel)
        
        title = Label("SETTINGS", SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 180,
                     font_size=24, color=COLORS['text_yellow'], align="center")
        self.settings_panel.add_child(title)
        
        # Settings options
        settings = [
            ("Music Volume", 'music_volume', 0.0, 1.0),
            ("SFX Volume", 'sfx_volume', 0.0, 1.0),
            ("Text Speed", 'text_speed', 0.5, 2.0),
            ("Auto Save", 'auto_save', 0, 1),
            ("Difficulty", 'difficulty', 0, 2),  # 0=easy, 1=normal, 2=hard
        ]
        
        for i, (label, key, min_v, max_v) in enumerate(settings):
            y = SCREEN_HEIGHT // 2 - 120 + i * 50
            lbl = Label(label, SCREEN_WIDTH // 2 - 200, y, font_size=16, color=COLORS['text_white'])
            self.settings_panel.add_child(lbl)
            
            if key == 'difficulty':
                diff_names = ['Easy', 'Normal', 'Hard']
                current = self.game.settings.get(key, 'normal')
                if isinstance(current, str):
                    current_idx = {'easy': 0, 'normal': 1, 'hard': 2}.get(current, 1)
                else:
                    current_idx = current if isinstance(current, int) else 1
                btn = Button(diff_names[current_idx], SCREEN_WIDTH // 2 + 50, y, 120, 36,
                           font_size=14, callback=lambda k=key: self._cycle_setting(k, [0,1,2]))
            else:
                current = self.game.settings.get(key, 0.5)
                btn = Button(f"{int(current * 100)}%", SCREEN_WIDTH // 2 + 50, y, 80, 36,
                           font_size=14, callback=lambda k=key: self._adjust_setting(k, 0.1))
            
            self.settings_panel.add_child(btn)
        
        back_btn = Button("BACK", SCREEN_WIDTH // 2 - 80, SCREEN_HEIGHT // 2 + 130, 160, 40,
                         font_size=16, callback=lambda: self.set_state(GameState.MENU))
        self.settings_panel.add_child(back_btn)
    
    def _cycle_setting(self, key: str, values: List):
        current = self.game.settings.get(key, 0)
        idx = values.index(current) if current in values else 0
        self.game.settings[key] = values[(idx + 1) % len(values)]
        self._build_settings_ui()  # Rebuild to update button text
    
    def _adjust_setting(self, key: str, step: float):
        current = self.game.settings.get(key, 0.5)
        self.game.settings[key] = max(0, min(1, current + step))
        self._build_settings_ui()
    
    def _build_pause_ui(self):
        self.pause_panel = Panel(SCREEN_WIDTH // 2 - 200, SCREEN_HEIGHT // 2 - 150, 400, 300,
                                bg_color=COLORS['ui_bg'], border_color=COLORS['ui_highlight'], border_width=2)
        self.pause_panel.visible = False
        self.root.add_child(self.pause_panel)
        
        title = Label("PAUSED", SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 120,
                     font_size=32, color=COLORS['text_yellow'], align="center")
        self.pause_panel.add_child(title)
        
        btn1 = Button("RESUME", SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 - 40, 200, 40,
                     font_size=18, callback=lambda: self.set_state(GameState.PLAYING))
        self.pause_panel.add_child(btn1)
        
        btn2 = Button("SAVE GAME", SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 + 10, 200, 40,
                     font_size=16, callback=lambda: self._quick_save())
        self.pause_panel.add_child(btn2)
        
        btn3 = Button("SETTINGS", SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 + 60, 200, 40,
                     font_size=16, callback=lambda: self.set_state(GameState.SETTINGS))
        self.pause_panel.add_child(btn3)
        
        btn4 = Button("MAIN MENU", SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 + 110, 200, 40,
                     font_size=16, callback=lambda: self.set_state(GameState.MENU))
        self.pause_panel.add_child(btn4)
    
    def update_hud(self):
        """Update HUD elements with current game state."""
        if self.game.state != GameState.PLAYING:
            return
        
        player = self.game.player
        time_mgr = self.game.time_manager
        
        # Day/Time
        self.day_label.text = f"Day {time_mgr.current_day}"
        time_names = {6: 'DAWN', 8: 'DAY', 18: 'DUSK', 20: 'NIGHT'}
        tod = time_mgr.time_of_day.value.upper()
        self.time_label.text = f"{time_mgr.hour_display} - {tod}"
        
        # Stat bars
        for stat_id, bar in self.stat_bars.items():
            bar.value = player.stats.get(stat_id, 0)
            bar.max_value = player.max_stats.get(stat_id, 100)
            
            # Critical indicators
            crit_label = getattr(self, f'{stat_id}_crit', None)
            if crit_label:
                crit_label.visible = player.stats.get(stat_id, 100) <= CRITICAL_THRESHOLD
        
        # Raft HP
        self.raft_bar.value = player.raft_hp
        self.raft_bar.max_value = player.raft_max_hp
        
        # Quick stats
        self.fish_count_label.text = f"Fish: {player.total_fish_caught}"
        self.water_count_label.text = f"Water: {player.total_water_collected}"
        self.day_count_label.text = f"Day: {player.days_survived}"
        
        # Message log
        for child in list(self.message_log_panel.children):
            if isinstance(child, Label):
                self.message_log_panel.remove_child(child)
        
        for i, msg in enumerate(self.game.message_log[-5:]):
            lbl = Label(msg['text'], 20, SCREEN_HEIGHT - 150 + i * 25, 
                       font_size=12, color=msg['color'])
            self.message_log_panel.add_child(lbl)
    
    def update_inventory(self):
        """Update inventory slot displays."""
        for slot in self.inv_slots:
            slot.update_item()
    
    def update_crafting(self):
        """Refresh crafting list."""
        self._refresh_crafting_list()
        if hasattr(self, 'selected_recipe'):
            self._select_recipe(self.selected_recipe)