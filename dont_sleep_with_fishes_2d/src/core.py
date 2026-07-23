"""
Core game engine for Don't Sleep With The Fishes 2D
"""
import pygame
import sys
import os
import json
import random
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, field
from enum import Enum

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, GAME_TITLE, COLORS,
    INITIAL_STATS, STAT_DECAY_PER_HOUR, STAT_DECAY_SLEEP,
    SECONDS_PER_GAME_HOUR, HOURS_PER_DAY, DAY_START_HOUR, NIGHT_START_HOUR,
    DEATH_THRESHOLD, CRITICAL_THRESHOLD, WARNING_THRESHOLD,
    MAX_INVENTORY_SLOTS, MAX_STACK_SIZE,
    ITEMS, CRAFTING_RECIPES, EVENTS, STARTING_INVENTORY,
    RAFT_UPGRADES, FISHING_BASE_SUCCESS, FISHING_TIME_COST,
    FISHING_ENERGY_COST, FISHING_HUNGER_COST, FISHING_THIRST_COST,
)

class GameState(Enum):
    MENU = "menu"
    PLAYING = "playing"
    PAUSED = "paused"
    EVENT = "event"
    INVENTORY = "inventory"
    CRAFTING = "crafting"
    SLEEPING = "sleeping"
    GAME_OVER = "game_over"
    VICTORY = "victory"
    SETTINGS = "settings"

class TimeOfDay(Enum):
    DAWN = "dawn"      # 6-8
    DAY = "day"        # 8-18
    DUSK = "dusk"      # 18-20
    NIGHT = "night"    # 20-6

@dataclass
class ItemStack:
    item_id: str
    count: int = 1
    durability: Optional[int] = None
    ammo: Optional[int] = None
    uses: Optional[int] = None
    
    def __post_init__(self):
        item_data = ITEMS.get(self.item_id, {})
        max_stack = item_data.get('stack', MAX_STACK_SIZE)
        self.count = min(self.count, max_stack)
        if self.durability is None and 'durability' in item_data:
            self.durability = item_data['durability']
        if self.ammo is None and 'ammo' in item_data:
            self.ammo = item_data['ammo']
        if self.uses is None and 'uses' in item_data:
            self.uses = item_data['uses']
    
    @property
    def item_data(self) -> Dict:
        return ITEMS.get(self.item_id, {})
    
    @property
    def name(self) -> str:
        return self.item_data.get('name', self.item_id)
    
    @property
    def icon(self) -> str:
        return self.item_data.get('icon', self.item_id)
    
    @property
    def item_type(self) -> str:
        return self.item_data.get('type', 'misc')
    
    @property
    def description(self) -> str:
        return self.item_data.get('description', '')
    
    @property
    def rarity(self) -> str:
        return self.item_data.get('rarity', 'common')
    
    @property
    def max_stack(self) -> int:
        return self.item_data.get('stack', MAX_STACK_SIZE)
    
    def can_stack_with(self, other: 'ItemStack') -> bool:
        return self.item_id == other.item_id and self.count < self.max_stack
    
    def use(self, game) -> bool:
        """Use/consume the item. Returns True if consumed."""
        item_data = self.item_data
        item_type = item_data.get('type')
        
        if item_type == 'food' or item_type == 'water':
            # Consumable
            game.player.modify_stat('hunger', item_data.get('hunger', 0))
            game.player.modify_stat('thirst', item_data.get('thirst', 0))
            game.player.modify_stat('health', item_data.get('health', 0))
            game.player.modify_stat('sanity', item_data.get('sanity', 0))
            self.count -= 1
            return self.count <= 0
            
        elif item_type == 'medical':
            game.player.modify_stat('health', item_data.get('health', 0))
            game.player.modify_stat('sanity', item_data.get('sanity', 0))
            self.count -= 1
            return self.count <= 0
            
        elif item_type == 'tool':
            # Tools don't get consumed on use (usually)
            if self.durability is not None:
                self.durability -= 1
                if self.durability <= 0:
                    self.count -= 1
                    return self.count <= 0
            if self.uses is not None:
                self.uses -= 1
                if self.uses <= 0:
                    self.count -= 1
                    return self.count <= 0
            if self.ammo is not None:
                self.ammo -= 1
                if self.ammo <= 0:
                    self.count -= 1
                    return self.count <= 0
            return False
            
        return False
    
    def to_dict(self) -> Dict:
        return {
            'item_id': self.item_id,
            'count': self.count,
            'durability': self.durability,
            'ammo': self.ammo,
            'uses': self.uses,
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'ItemStack':
        return cls(
            item_id=data['item_id'],
            count=data.get('count', 1),
            durability=data.get('durability'),
            ammo=data.get('ammo'),
            uses=data.get('uses'),
        )

class Inventory:
    def __init__(self, max_slots: int = MAX_INVENTORY_SLOTS):
        self.slots: List[Optional[ItemStack]] = [None] * max_slots
        self.max_slots = max_slots
    
    def add_item(self, item_id: str, count: int = 1) -> int:
        """Add item to inventory. Returns amount actually added."""
        item_data = ITEMS.get(item_id, {})
        max_stack = item_data.get('stack', MAX_STACK_SIZE)
        remaining = count
        
        # Try to stack with existing items first
        for i, slot in enumerate(self.slots):
            if slot and slot.item_id == item_id and slot.count < max_stack:
                can_add = min(remaining, max_stack - slot.count)
                slot.count += can_add
                remaining -= can_add
                if remaining <= 0:
                    return count
        
        # Find empty slots
        for i, slot in enumerate(self.slots):
            if slot is None:
                can_add = min(remaining, max_stack)
                self.slots[i] = ItemStack(item_id, can_add)
                remaining -= can_add
                if remaining <= 0:
                    return count
        
        return count - remaining
    
    def remove_item(self, item_id: str, count: int = 1) -> bool:
        """Remove item from inventory. Returns True if successful."""
        remaining = count
        for slot in self.slots:
            if slot and slot.item_id == item_id:
                can_remove = min(remaining, slot.count)
                slot.count -= can_remove
                remaining -= can_remove
                if slot.count <= 0:
                    self.slots[self.slots.index(slot)] = None
                if remaining <= 0:
                    return True
        return False
    
    def has_item(self, item_id: str, count: int = 1) -> bool:
        """Check if inventory has at least count of item."""
        total = 0
        for slot in self.slots:
            if slot and slot.item_id == item_id:
                total += slot.count
                if total >= count:
                    return True
        return False
    
    def get_item_count(self, item_id: str) -> int:
        total = 0
        for slot in self.slots:
            if slot and slot.item_id == item_id:
                total += slot.count
        return total
    
    def get_first_slot(self, item_id: str) -> Optional[int]:
        for i, slot in enumerate(self.slots):
            if slot and slot.item_id == item_id:
                return i
        return None
    
    def get_empty_slots(self) -> int:
        return sum(1 for slot in self.slots if slot is None)
    
    def is_full(self) -> bool:
        return all(slot is not None for slot in self.slots)
    
    def get_items_by_type(self, item_type: str) -> List[tuple]:
        """Return list of (slot_index, ItemStack) for items of given type."""
        result = []
        for i, slot in enumerate(self.slots):
            if slot and slot.item_type == item_type:
                result.append((i, slot))
        return result
    
    def to_dict(self) -> List:
        return [slot.to_dict() if slot else None for slot in self.slots]
    
    @classmethod
    def from_dict(cls, data: List, max_slots: int = MAX_INVENTORY_SLOTS) -> 'Inventory':
        inv = cls(max_slots)
        for i, slot_data in enumerate(data):
            if slot_data and i < max_slots:
                inv.slots[i] = ItemStack.from_dict(slot_data)
        return inv

class Player:
    def __init__(self):
        self.stats = INITIAL_STATS.copy()
        self.max_stats = {k: 100 for k in INITIAL_STATS}
        self.inventory = Inventory()
        self.raft_hp = 100
        self.raft_max_hp = 100
        self.raft_upgrades: List[str] = []
        self.days_survived = 0
        self.total_fish_caught = 0
        self.total_water_collected = 0
        self.total_crafted = 0
        self.shark_repellent_active = 0  # nights remaining
        self.has_map_fragments = 0
        self.has_captain_log = False
        self.has_artifact = False
        self.true_ending_unlocked = False
        
        # Add starting items
        for item_id, count in STARTING_INVENTORY.items():
            self.inventory.add_item(item_id, count)
    
    def modify_stat(self, stat: str, amount: float):
        if stat in self.stats:
            self.stats[stat] = max(0, min(self.max_stats.get(stat, 100), self.stats[stat] + amount))
    
    def get_stat(self, stat: str) -> float:
        return self.stats.get(stat, 0)
    
    def is_alive(self) -> bool:
        return all(v > DEATH_THRESHOLD for v in self.stats.values())
    
    def get_critical_stats(self) -> List[str]:
        return [k for k, v in self.stats.items() if v <= CRITICAL_THRESHOLD]
    
    def get_warning_stats(self) -> List[str]:
        return [k for k, v in self.stats.items() if v <= WARNING_THRESHOLD]
    
    def apply_hourly_decay(self, is_sleeping: bool = False):
        decay = STAT_DECAY_SLEEP if is_sleeping else STAT_DECAY_PER_HOUR
        for stat, amount in decay.items():
            self.modify_stat(stat, -amount if amount > 0 else amount)
        
        # Raft passive effects
        if 'water_tank' in self.raft_upgrades:
            self.modify_stat('thirst', 2)  # Passive water collection
        if 'fishing_rack' in self.raft_upgrades:
            self.inventory.add_item('fish_raw', 1)
            self.total_fish_caught += 1
    
    def sleep(self, hours: int = 8):
        """Process sleep for given hours."""
        for _ in range(hours):
            self.apply_hourly_decay(is_sleeping=True)
        
        # Shelter bonus
        if 'shelter' in self.raft_upgrades:
            self.modify_stat('energy', 10)
    
    def can_craft(self, recipe_id: str) -> bool:
        recipe = CRAFTING_RECIPES.get(recipe_id, {})
        ingredients = recipe.get('ingredients', {})
        for item_id, count in ingredients.items():
            if item_id == 'fire':
                if not self.inventory.has_item('lighter') and not self.inventory.has_item('fire'):
                    return False
            elif not self.inventory.has_item(item_id, count):
                return False
        return True
    
    def craft(self, recipe_id: str, game) -> bool:
        if not self.can_craft(recipe_id):
            return False
        
        recipe = CRAFTING_RECIPES[recipe_id]
        ingredients = recipe.get('ingredients', {})
        
        # Consume ingredients
        for item_id, count in ingredients.items():
            if item_id == 'fire':
                # Fire is not consumed, just needs to exist
                pass
            else:
                self.inventory.remove_item(item_id, count)
        
        # Apply costs
        self.modify_stat('energy', -recipe.get('energy_cost', 0))
        game.time_manager.advance_hours(recipe.get('time_cost', 0))
        
        # Give result
        output_item = recipe_id
        self.inventory.add_item(output_item, 1)
        self.total_crafted += 1
        
        return True
    
    def upgrade_raft(self, upgrade_id: str) -> bool:
        if upgrade_id in self.raft_upgrades:
            return False
        
        upgrade = RAFT_UPGRADES.get(upgrade_id)
        if not upgrade:
            return False
        
        cost = upgrade.get('cost', {})
        for item_id, count in cost.items():
            if not self.inventory.has_item(item_id, count):
                return False
        
        # Pay cost
        for item_id, count in cost.items():
            self.inventory.remove_item(item_id, count)
        
        # Apply upgrade
        self.raft_upgrades.append(upgrade_id)
        if 'max_hp_bonus' in upgrade:
            self.raft_max_hp += upgrade['max_hp_bonus']
            self.raft_hp = min(self.raft_hp + upgrade['max_hp_bonus'], self.raft_max_hp)
        if 'inventory_bonus' in upgrade:
            self.inventory.max_slots += upgrade['inventory_bonus']
            # Extend slots list
            while len(self.inventory.slots) < self.inventory.max_slots:
                self.inventory.slots.append(None)
        
        return True
    
    def damage_raft(self, amount: int):
        reduction = 0.5 if 'reinforced_hull' in self.raft_upgrades else 1.0
        self.raft_hp = max(0, self.raft_hp - int(amount * reduction))
    
    def repair_raft(self, amount: int):
        self.raft_hp = min(self.raft_max_hp, self.raft_hp + amount)
    
    def to_dict(self) -> Dict:
        return {
            'stats': self.stats,
            'inventory': self.inventory.to_dict(),
            'raft_hp': self.raft_hp,
            'raft_max_hp': self.raft_max_hp,
            'raft_upgrades': self.raft_upgrades,
            'days_survived': self.days_survived,
            'total_fish_caught': self.total_fish_caught,
            'total_water_collected': self.total_water_collected,
            'total_crafted': self.total_crafted,
            'shark_repellent_active': self.shark_repellent_active,
            'has_map_fragments': self.has_map_fragments,
            'has_captain_log': self.has_captain_log,
            'has_artifact': self.has_artifact,
            'true_ending_unlocked': self.true_ending_unlocked,
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Player':
        player = cls()
        player.stats = data.get('stats', INITIAL_STATS.copy())
        player.inventory = Inventory.from_dict(data.get('inventory', []))
        player.raft_hp = data.get('raft_hp', 100)
        player.raft_max_hp = data.get('raft_max_hp', 100)
        player.raft_upgrades = data.get('raft_upgrades', [])
        player.days_survived = data.get('days_survived', 0)
        player.total_fish_caught = data.get('total_fish_caught', 0)
        player.total_water_collected = data.get('total_water_collected', 0)
        player.total_crafted = data.get('total_crafted', 0)
        player.shark_repellent_active = data.get('shark_repellent_active', 0)
        player.has_map_fragments = data.get('has_map_fragments', 0)
        player.has_captain_log = data.get('has_captain_log', False)
        player.has_artifact = data.get('has_artifact', False)
        player.true_ending_unlocked = data.get('true_ending_unlocked', False)
        return player

class TimeManager:
    def __init__(self):
        self.current_hour = 8  # Start at 8 AM
        self.current_day = 1
        self.time_accumulator = 0.0
        self.paused = False
        self.time_scale = 1.0
    
    @property
    def time_of_day(self) -> TimeOfDay:
        hour = self.current_hour
        if 6 <= hour < 8:
            return TimeOfDay.DAWN
        elif 8 <= hour < 18:
            return TimeOfDay.DAY
        elif 18 <= hour < 20:
            return TimeOfDay.DUSK
        else:
            return TimeOfDay.NIGHT
    
    @property
    def is_day(self) -> bool:
        return self.time_of_day in (TimeOfDay.DAWN, TimeOfDay.DAY, TimeOfDay.DUSK)
    
    @property
    def is_night(self) -> bool:
        return self.time_of_day == TimeOfDay.NIGHT
    
    @property
    def hour_display(self) -> str:
        return f"{self.current_hour:02d}:00"
    
    @property
    def day_display(self) -> str:
        return f"Day {self.current_day}"
    
    def update(self, dt: float):
        if self.paused:
            return
        self.time_accumulator += dt * self.time_scale
        while self.time_accumulator >= SECONDS_PER_GAME_HOUR:
            self.time_accumulator -= SECONDS_PER_GAME_HOUR
            self.advance_hours(1)
    
    def advance_hours(self, hours: int):
        for _ in range(hours):
            self.current_hour += 1
            if self.current_hour >= 24:
                self.current_hour = 0
                self.current_day += 1
    
    def set_time(self, hour: int, day: Optional[int] = None):
        self.current_hour = hour % 24
        if day is not None:
            self.current_day = day
    
    def skip_to_dawn(self):
        if self.is_night:
            hours_until_dawn = (6 + 24 - self.current_hour) % 24
            self.advance_hours(hours_until_dawn)
    
    def to_dict(self) -> Dict:
        return {
            'current_hour': self.current_hour,
            'current_day': self.current_day,
            'time_accumulator': self.time_accumulator,
            'time_scale': self.time_scale,
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'TimeManager':
        tm = cls()
        tm.current_hour = data.get('current_hour', 8)
        tm.current_day = data.get('current_day', 1)
        tm.time_accumulator = data.get('time_accumulator', 0.0)
        tm.time_scale = data.get('time_scale', 1.0)
        return tm

class EventManager:
    def __init__(self, game):
        self.game = game
        self.current_event = None
        self.event_history: List[str] = []
        self.special_events_triggered: set = set()
    
    def check_random_event(self, force_type: Optional[str] = None) -> Optional[Dict]:
        """Check if a random event should trigger."""
        player = self.game.player
        time_mgr = self.game.time_manager
        
        # Determine event pool
        if force_type:
            event_pool = {k: v for k, v in EVENTS.items() if v['type'] == force_type}
        elif time_mgr.is_night:
            event_pool = {k: v for k, v in EVENTS.items() if v['type'] == 'night'}
        else:
            event_pool = {k: v for k, v in EVENTS.items() if v['type'] == 'day'}
        
        # Add special events (low chance)
        if random.random() < 0.05:
            special_pool = {k: v for k, v in EVENTS.items() if v['type'] == 'special'}
            event_pool.update(special_pool)
        
        if not event_pool:
            return None
        
        # Weighted random selection
        total_weight = sum(e.get('weight', 10) for e in event_pool.values())
        roll = random.uniform(0, total_weight)
        current = 0
        
        for event_id, event_data in event_pool.items():
            current += event_data.get('weight', 10)
            if roll <= current:
                # Check requirements
                if self._check_event_requirements(event_data):
                    return {'id': event_id, **event_data}
        
        return None
    
    def _check_event_requirements(self, event_data: Dict) -> bool:
        """Check if event requirements are met."""
        # Could add requirements like minimum day, specific items, etc.
        return True
    
    def trigger_event(self, event_id: Optional[str] = None) -> Optional[Dict]:
        if event_id:
            event_data = EVENTS.get(event_id)
            if event_data:
                self.current_event = {'id': event_id, **event_data}
        else:
            self.current_event = self.check_random_event()
        
        if self.current_event:
            self.event_history.append(self.current_event['id'])
        return self.current_event
    
    def resolve_choice(self, choice_index: int) -> Dict:
        """Resolve the player's choice for current event."""
        if not self.current_event:
            return {}
        
        choices = self.current_event.get('choices', [])
        if choice_index >= len(choices):
            return {}
        
        choice = choices[choice_index]
        effects = choice.get('effects', {})
        result = {'text': choice.get('text', ''), 'effects': {}}
        
        player = self.game.player
        inv = player.inventory
        time_mgr = self.game.time_manager
        
        # Check requirements
        require = choice.get('require')
        if require:
            if isinstance(require, str):
                if not inv.has_item(require):
                    result['effects']['failed'] = f"Requires {ITEMS[require]['name']}"
                    return result
            elif isinstance(require, dict):
                for item_id, count in require.items():
                    if not inv.has_item(item_id, count):
                        result['effects']['failed'] = f"Requires {count}x {ITEMS[item_id]['name']}"
                        return result
        
        # Apply effects
        for key, value in effects.items():
            if key in ['hunger', 'thirst', 'health', 'sanity', 'energy']:
                player.modify_stat(key, value)
                result['effects'][key] = value
            elif key == 'time':
                time_mgr.advance_hours(value)
                result['effects']['time'] = value
            elif key == 'rescue_chance':
                if random.random() < value:
                    result['effects']['rescued'] = True
                    self.game.victory(rescue=True)
                else:
                    result['effects']['rescue_failed'] = True
            elif key == 'escape_chance':
                if random.random() < value:
                    result['effects']['escaped'] = True
                    self.game.victory(escape=True)
            elif key == 'shark_deterred':
                player.shark_repellent_active = 1
            elif key == 'raft_damage':
                player.damage_raft(abs(value))
                result['effects']['raft_damage'] = value
            elif key == 'uses':
                # Handle tool uses
                pass
            elif key in ITEMS:
                if value > 0:
                    inv.add_item(key, value)
                else:
                    inv.remove_item(key, abs(value))
                result['effects'][key] = value
            elif key == 'require':
                pass  # Already checked
            elif key == 'map_fragment_chance' or key == 'captain_log_chance' or key == 'artifact_chance':
                if random.random() < value:
                    if key == 'map_fragment_chance':
                        player.has_map_fragments += 1
                        result['effects']['map_fragment'] = 1
                    elif key == 'captain_log_chance':
                        player.has_captain_log = True
                        result['effects']['captain_log'] = True
                    elif key == 'artifact_chance':
                        player.has_artifact = True
                        result['effects']['artifact'] = True
        
        # Special effects from choice text
        if 'fish_raw' in str(effects).lower() and 'fishing_bonus' in choice:
            bonus = choice.get('fishing_bonus', 0)
            # This modifies next fishing attempt
            self.game.next_fish_bonus = bonus
        
        self.current_event = None
        return result
    
    def to_dict(self) -> Dict:
        return {
            'current_event': self.current_event,
            'event_history': self.event_history,
            'special_events_triggered': list(self.special_events_triggered),
        }
    
    @classmethod
    def from_dict(cls, data: Dict, game) -> 'EventManager':
        em = cls(game)
        em.current_event = data.get('current_event')
        em.event_history = data.get('event_history', [])
        em.special_events_triggered = set(data.get('special_events_triggered', []))
        return em

class Game:
    def __init__(self):
        self.state = GameState.MENU
        self.player = Player()
        self.time_manager = TimeManager()
        self.event_manager = EventManager(self)
        self.next_fish_bonus = 0.0
        self.message_log: List[Dict] = []
        self.settings = {
            'music_volume': 0.5,
            'sfx_volume': 0.7,
            'text_speed': 1.0,
            'auto_save': True,
            'difficulty': 'normal',
        }
        self.running = True
        self.screen = None
        self.clock = None
        self.fonts = {}
        self.sprites = {}
        self.sounds = {}
    
    def add_message(self, text: str, color: tuple = COLORS['text_white'], duration: float = 3.0):
        self.message_log.append({
            'text': text,
            'color': color,
            'time': duration,
            'start_time': pygame.time.get_ticks() if pygame.get_init() else 0,
        })
        # Keep only last 50 messages
        if len(self.message_log) > 50:
            self.message_log.pop(0)
    
    def go_fishing(self) -> Dict:
        """Attempt to fish. Returns result dict."""
        player = self.player
        inv = player.inventory
        
        # Check energy
        if player.get_stat('energy') < FISHING_ENERGY_COST:
            return {'success': False, 'reason': 'Too tired to fish'}
        
        # Calculate success chance
        base_chance = FISHING_BASE_SUCCESS
        rod_bonus = 0
        spear_bonus = 0
        
        # Check for fishing rod
        rod_slot = inv.get_first_slot('fishing_rod')
        if rod_slot is not None:
            rod = inv.slots[rod_slot]
            rod_bonus = rod.item_data.get('fishing_bonus', 0.3)
            rod.use(self)  # Use durability
        
        # Check for spear
        spear_slot = inv.get_first_slot('spear')
        if spear_slot is not None:
            spear = inv.slots[spear_slot]
            spear_bonus = spear.item_data.get('fishing_bonus', 0.15)
            spear.use(self)
        
        total_chance = base_chance + rod_bonus + spear_bonus + self.next_fish_bonus
        self.next_fish_bonus = 0.0
        
        # Time of day modifier
        time_mgr = self.time_manager
        if time_mgr.time_of_day == TimeOfDay.DAWN or time_mgr.time_of_day == TimeOfDay.DUSK:
            total_chance += 0.15
        elif time_mgr.is_night:
            total_chance -= 0.2
        
        # Weather modifier (could be expanded)
        
        # Consume resources
        player.modify_stat('energy', -FISHING_ENERGY_COST)
        player.modify_stat('hunger', -FISHING_HUNGER_COST)
        player.modify_stat('thirst', -FISHING_THIRST_COST)
        time_mgr.advance_hours(FISHING_TIME_COST)
        
        # Roll for success
        success = random.random() < total_chance
        
        result = {
            'success': success,
            'chance': total_chance,
            'time_cost': FISHING_TIME_COST,
        }
        
        if success:
            # Determine catch
            catch_roll = random.random()
            if catch_roll < 0.6:
                # Common fish
                count = random.randint(1, 2)
                inv.add_item('fish_raw', count)
                result['catch'] = {'fish_raw': count}
            elif catch_roll < 0.85:
                # Good catch
                count = random.randint(2, 3)
                inv.add_item('fish_raw', count)
                result['catch'] = {'fish_raw': count}
            elif catch_roll < 0.95:
                # Rare catch
                inv.add_item('fish_raw', 1)
                inv.add_item('coconut_water', 1)
                result['catch'] = {'fish_raw': 1, 'coconut_water': 1}
            else:
                # Very rare
                inv.add_item('fish_raw', 2)
                rare_items = ['message_bottle', 'crate_supply', 'mysterious_artifact']
                rare = random.choice(rare_items)
                inv.add_item(rare, 1)
                result['catch'] = {'fish_raw': 2, rare: 1}
            
            player.total_fish_caught += result['catch'].get('fish_raw', 0)
            self.add_message(f"Caught {result['catch']}", COLORS['text_green'])
        else:
            self.add_message("Nothing bit...", COLORS['text_gray'])
            # Small chance of losing bait or getting injured
            if random.random() < 0.1:
                player.modify_stat('health', -5)
                self.add_message("A hook caught your finger!", COLORS['text_red'])
        
        return result
    
    def collect_water(self) -> Dict:
        """Collect salt water for purification."""
        player = self.player
        inv = player.inventory
        
        if player.get_stat('energy') < 5:
            return {'success': False, 'reason': 'Too tired'}
        
        player.modify_stat('energy', -5)
        player.modify_stat('thirst', -3)
        self.time_manager.advance_hours(1)
        
        count = random.randint(2, 4)
        inv.add_item('water_salt', count)
        player.total_water_collected += count
        
        return {'success': True, 'water_collected': count}
    
    def purify_water(self) -> Dict:
        """Purify salt water using fire and container."""
        inv = self.player.inventory
        
        if not inv.has_item('water_salt', 1):
            return {'success': False, 'reason': 'No salt water'}
        if not inv.has_item('container', 1):
            return {'success': False, 'reason': 'No container'}
        if not (inv.has_item('fire', 1) or inv.has_item('lighter', 1)):
            return {'success': False, 'reason': 'No fire source'}
        
        inv.remove_item('water_salt', 1)
        # Fire/lighter not consumed
        inv.add_item('water_purified', 1)
        self.player.modify_stat('energy', -5)
        self.time_manager.advance_hours(1)
        
        return {'success': True}
    
    def check_victory_conditions(self) -> Optional[str]:
        """Check if player has won. Returns victory type or None."""
        player = self.player
        
        # True ending: all map fragments + captain's log + artifact
        if player.has_map_fragments >= 4 and player.has_captain_log and player.has_artifact:
            player.true_ending_unlocked = True
            return 'true_ending'
        
        # Signal fire rescue
        if 'signal_tower' in player.raft_upgrades:
            if random.random() < 0.15:  # Daily check
                return 'rescue_signal'
        
        # Flare gun rescue
        if inv.has_item('flare', 1):
            flare_slot = inv.get_first_slot('flare')
            if flare_slot is not None:
                flare = inv.slots[flare_slot]
                if flare.ammo and flare.ammo > 0:
                    if random.random() < 0.3:
                        return 'rescue_flare'
        
        # Radio rescue (if electronics + repair)
        if 'electronics' in [slot.item_id for slot in inv.slots if slot]:
            if random.random() < 0.05:
                return 'rescue_radio'
        
        return None
    
    def check_death(self) -> Optional[str]:
        """Check if player has died. Returns death reason or None."""
        player = self.player
        
        if player.raft_hp <= 0:
            return 'raft_destroyed'
        
        for stat, value in player.stats.items():
            if value <= DEATH_THRESHOLD:
                return f'{stat}_depleted'
        
        return None
    
    def update(self, dt: float):
        if self.state != GameState.PLAYING:
            return
        
        self.time_manager.update(dt)
        
        # Hourly stat decay
        if self.time_manager.time_accumulator < dt * self.time_manager.time_scale:
            self.player.apply_hourly_decay()
        
        # Check for random events (10% chance per hour)
        if random.random() < 0.1 * dt:
            event = self.event_manager.check_random_event()
            if event:
                self.state = GameState.EVENT
                self.event_manager.current_event = event
        
        # Check victory
        victory_type = self.check_victory_conditions()
        if victory_type:
            self.victory(victory_type)
        
        # Check death
        death_reason = self.check_death()
        if death_reason:
            self.game_over(death_reason)
        
        # Update message log
        current_time = pygame.time.get_ticks() if pygame.get_init() else 0
        self.message_log = [
            msg for msg in self.message_log
            if current_time - msg['start_time'] < msg['time'] * 1000
        ]
    
    def victory(self, victory_type: str = 'rescue'):
        self.state = GameState.VICTORY
        self.victory_type = victory_type
    
    def game_over(self, reason: str):
        self.state = GameState.GAME_OVER
        self.death_reason = reason
    
    def save_game(self, slot: int = 0) -> bool:
        """Save game to file."""
        save_data = {
            'player': self.player.to_dict(),
            'time': self.time_manager.to_dict(),
            'events': self.event_manager.to_dict(),
            'settings': self.settings,
            'version': '1.0',
        }
        
        save_dir = os.path.join(os.path.expanduser('~'), '.dont_sleep_with_fishes', 'saves')
        os.makedirs(save_dir, exist_ok=True)
        save_path = os.path.join(save_dir, f'save_{slot}.json')
        
        try:
            with open(save_path, 'w') as f:
                json.dump(save_data, f, indent=2)
            return True
        except Exception as e:
            print(f"Save failed: {e}")
            return False
    
    def load_game(self, slot: int = 0) -> bool:
        """Load game from file."""
        save_path = os.path.join(
            os.path.expanduser('~'), '.dont_sleep_with_fishes', 'saves', f'save_{slot}.json'
        )
        
        if not os.path.exists(save_path):
            return False
        
        try:
            with open(save_path, 'r') as f:
                save_data = json.load(f)
            
            self.player = Player.from_dict(save_data['player'])
            self.time_manager = TimeManager.from_dict(save_data['time'])
            self.event_manager = EventManager.from_dict(save_data['events'], self)
            self.settings.update(save_data.get('settings', {}))
            
            return True
        except Exception as e:
            print(f"Load failed: {e}")
            return False
    
    def get_save_info(self, slot: int = 0) -> Optional[Dict]:
        """Get info about a save file without loading."""
        save_path = os.path.join(
            os.path.expanduser('~'), '.dont_sleep_with_fishes', 'saves', f'save_{slot}.json'
        )
        
        if not os.path.exists(save_path):
            return None
        
        try:
            with open(save_path, 'r') as f:
                save_data = json.load(f)
            
            player_data = save_data.get('player', {})
            time_data = save_data.get('time', {})
            
            return {
                'day': time_data.get('current_day', 1),
                'hour': time_data.get('current_hour', 8),
                'health': player_data.get('stats', {}).get('health', 0),
                'hunger': player_data.get('stats', {}).get('hunger', 0),
                'thirst': player_data.get('stats', {}).get('thirst', 0),
                'sanity': player_data.get('stats', {}).get('sanity', 0),
                'raft_hp': player_data.get('raft_hp', 100),
                'upgrades': len(player_data.get('raft_upgrades', [])),
            }
        except:
            return None