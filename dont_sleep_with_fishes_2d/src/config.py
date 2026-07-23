"""
Game configuration and constants for Don't Sleep With The Fishes 2D
"""
import os

# Game window settings
SCREEN_WIDTH = 1024
SCREEN_HEIGHT = 768
FPS = 60
GAME_TITLE = "Don't Sleep With The Fishes"

# Colors (pixel art palette)
COLORS = {
    'bg_dark': (15, 15, 35),
    'bg_ocean': (10, 25, 55),
    'bg_night': (5, 10, 30),
    'ui_bg': (20, 20, 40, 200),
    'ui_border': (80, 80, 120),
    'ui_highlight': (120, 180, 255),
    'text_white': (240, 240, 240),
    'text_gray': (160, 160, 180),
    'text_yellow': (255, 220, 100),
    'text_red': (255, 80, 80),
    'text_green': (100, 255, 120),
    'text_blue': (100, 200, 255),
    'health_high': (80, 220, 100),
    'health_mid': (255, 200, 60),
    'health_low': (255, 60, 60),
    'water_blue': (30, 100, 180),
    'fish_silver': (180, 190, 200),
    'wood_brown': (120, 80, 40),
    'rope_tan': (160, 140, 100),
    'metal_gray': (140, 140, 150),
    'food_orange': (255, 140, 40),
    'med_red': (200, 50, 50),
    'special_gold': (255, 215, 0),
}

# Game paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, 'assets')
SPRITES_DIR = os.path.join(ASSETS_DIR, 'sprites')
FONTS_DIR = os.path.join(ASSETS_DIR, 'fonts')
SOUNDS_DIR = os.path.join(ASSETS_DIR, 'sounds')

# Game balance constants
INITIAL_STATS = {
    'health': 100,
    'hunger': 100,
    'thirst': 100,
    'sanity': 100,
    'energy': 100,
}

STAT_DECAY_PER_HOUR = {
    'hunger': 3,
    'thirst': 5,
    'sanity': 1,
    'energy': 2,
}

STAT_DECAY_SLEEP = {
    'hunger': 10,
    'thirst': 15,
    'sanity': -10,  # Sleep restores sanity
    'energy': -30,  # Sleep restores energy
}

# Time system
SECONDS_PER_GAME_HOUR = 30  # Real seconds per game hour
HOURS_PER_DAY = 24
DAY_START_HOUR = 6
NIGHT_START_HOUR = 18

# Survival thresholds
DEATH_THRESHOLD = 0
CRITICAL_THRESHOLD = 15
WARNING_THRESHOLD = 30

# Inventory
MAX_INVENTORY_SLOTS = 20
MAX_STACK_SIZE = 99

# Fishing
FISHING_BASE_SUCCESS = 0.4
FISHING_TIME_COST = 2  # hours
FISHING_ENERGY_COST = 10
FISHING_HUNGER_COST = 5
FISHING_THIRST_COST = 5

# Crafting recipes (output_item: {ingredients: {item: count}, time_cost, energy_cost})
CRAFTING_RECIPES = {
    'water_purified': {
        'ingredients': {'water_salt': 1, 'fire': 1, 'container': 1},
        'time_cost': 1,
        'energy_cost': 5,
        'description': 'Boil salt water to make it drinkable'
    },
    'cooked_fish': {
        'ingredients': {'fish_raw': 1, 'fire': 1},
        'time_cost': 1,
        'energy_cost': 3,
        'description': 'Cook raw fish over fire'
    },
    'fish_soup': {
        'ingredients': {'fish_raw': 1, 'water_purified': 1, 'fire': 1, 'container': 1},
        'time_cost': 2,
        'energy_cost': 8,
        'description': 'Nutritious soup restores more hunger and thirst'
    },
    'rope': {
        'ingredients': {'cloth': 3},
        'time_cost': 1,
        'energy_cost': 5,
        'description': 'Braid cloth into strong rope'
    },
    'fishing_rod': {
        'ingredients': {'wood': 2, 'rope': 1, 'metal_scrap': 1},
        'time_cost': 2,
        'energy_cost': 10,
        'description': 'Craft a proper fishing rod'
    },
    'spear': {
        'ingredients': {'wood': 2, 'metal_scrap': 2, 'rope': 1},
        'time_cost': 2,
        'energy_cost': 12,
        'description': 'Weapon for defense and fishing'
    },
    'water_catcher': {
        'ingredients': {'plastic_sheet': 1, 'container': 1, 'rope': 1},
        'time_cost': 1,
        'energy_cost': 5,
        'description': 'Collect rain water automatically'
    },
    'signal_fire': {
        'ingredients': {'wood': 5, 'cloth': 2, 'lighter': 1},
        'time_cost': 1,
        'energy_cost': 15,
        'description': 'Signal for rescue - chance to win'
    },
    'repair_kit': {
        'ingredients': {'metal_scrap': 3, 'cloth': 2, 'tape': 1},
        'time_cost': 2,
        'energy_cost': 10,
        'description': 'Repair the raft'
    },
    'medicine': {
        'ingredients': {'herbs': 2, 'water_purified': 1, 'container': 1, 'fire': 1},
        'time_cost': 2,
        'energy_cost': 8,
        'description': 'Restore health and sanity'
    },
    'shark_repellent': {
        'ingredients': {'herbs': 3, 'chemicals': 1, 'container': 1},
        'time_cost': 2,
        'energy_cost': 10,
        'description': 'Keeps sharks away for one night'
    },
}

# Items database
ITEMS = {
    # Consumables - Food
    'fish_raw': {
        'name': 'Raw Fish',
        'type': 'food',
        'icon': 'fish_raw',
        'stack': 10,
        'hunger': 15,
        'thirst': -5,
        'health': -5,
        'sanity': -2,
        'description': 'Freshly caught. Risky to eat raw.',
        'rarity': 'common',
    },
    'fish_cooked': {
        'name': 'Cooked Fish',
        'type': 'food',
        'icon': 'fish_cooked',
        'stack': 10,
        'hunger': 35,
        'thirst': -2,
        'health': 5,
        'sanity': 2,
        'description': 'Safe and nutritious.',
        'rarity': 'common',
    },
    'fish_soup': {
        'name': 'Fish Soup',
        'type': 'food',
        'icon': 'fish_soup',
        'stack': 5,
        'hunger': 40,
        'thirst': 25,
        'health': 10,
        'sanity': 5,
        'description': 'Warm and comforting. Best meal.',
        'rarity': 'uncommon',
    },
    'canned_food': {
        'name': 'Canned Food',
        'type': 'food',
        'icon': 'canned_food',
        'stack': 5,
        'hunger': 30,
        'thirst': -5,
        'health': 0,
        'sanity': 0,
        'description': 'Salty but reliable.',
        'rarity': 'uncommon',
    },
    'emergency_rations': {
        'name': 'Emergency Rations',
        'type': 'food',
        'icon': 'rations',
        'stack': 3,
        'hunger': 50,
        'thirst': -10,
        'health': 5,
        'sanity': 5,
        'description': 'High-calorie military ration.',
        'rarity': 'rare',
    },
    'seaweed': {
        'name': 'Edible Seaweed',
        'type': 'food',
        'icon': 'seaweed',
        'stack': 20,
        'hunger': 8,
        'thirst': -3,
        'health': 2,
        'sanity': 0,
        'description': 'Slimy but edible.',
        'rarity': 'common',
    },
    'seabird_meat': {
        'name': 'Seabird Meat',
        'type': 'food',
        'icon': 'seabird_meat',
        'stack': 5,
        'hunger': 25,
        'thirst': -5,
        'health': 0,
        'sanity': -5,
        'description': 'Tastes like regret.',
        'rarity': 'rare',
    },

    # Consumables - Water
    'water_salt': {
        'name': 'Salt Water',
        'type': 'water',
        'icon': 'water_salt',
        'stack': 20,
        'hunger': 0,
        'thirst': -20,
        'health': -10,
        'sanity': -5,
        'description': 'DO NOT DRINK. Use for crafting.',
        'rarity': 'common',
    },
    'water_purified': {
        'name': 'Purified Water',
        'type': 'water',
        'icon': 'water_purified',
        'stack': 10,
        'hunger': 0,
        'thirst': 40,
        'health': 5,
        'sanity': 2,
        'description': 'Clean, drinkable water.',
        'rarity': 'common',
    },
    'water_rain': {
        'name': 'Rain Water',
        'type': 'water',
        'icon': 'water_rain',
        'stack': 10,
        'hunger': 0,
        'thirst': 30,
        'health': 0,
        'sanity': 0,
        'description': 'Collected from rain. Safe.',
        'rarity': 'common',
    },
    'coconut_water': {
        'name': 'Coconut Water',
        'type': 'water',
        'icon': 'coconut',
        'stack': 5,
        'hunger': 5,
        'thirst': 35,
        'health': 5,
        'sanity': 3,
        'description': 'Natural electrolytes.',
        'rarity': 'uncommon',
    },

    # Consumables - Medical
    'medicine': {
        'name': 'Medicine',
        'type': 'medical',
        'icon': 'medicine',
        'stack': 3,
        'hunger': 0,
        'thirst': 0,
        'health': 30,
        'sanity': 15,
        'description': 'Restores health and sanity.',
        'rarity': 'rare',
    },
    'bandages': {
        'name': 'Bandages',
        'type': 'medical',
        'icon': 'bandages',
        'stack': 5,
        'hunger': 0,
        'thirst': 0,
        'health': 15,
        'sanity': 0,
        'description': 'Stops bleeding.',
        'rarity': 'uncommon',
    },
    'painkillers': {
        'name': 'Painkillers',
        'type': 'medical',
        'icon': 'painkillers',
        'stack': 4,
        'hunger': 0,
        'thirst': 0,
        'health': 10,
        'sanity': 10,
        'description': 'Numbs pain and calms nerves.',
        'rarity': 'uncommon',
    },
    'antibiotics': {
        'name': 'Antibiotics',
        'type': 'medical',
        'icon': 'antibiotics',
        'stack': 2,
        'hunger': 0,
        'thirst': 0,
        'health': 25,
        'sanity': 5,
        'description': 'Cures infection.',
        'rarity': 'rare',
    },
    'herbs': {
        'name': 'Medicinal Herbs',
        'type': 'material',
        'icon': 'herbs',
        'stack': 10,
        'hunger': 0,
        'thirst': 0,
        'health': 5,
        'sanity': 2,
        'description': 'Can be eaten or crafted into medicine.',
        'rarity': 'uncommon',
    },

    # Tools
    'knife': {
        'name': 'Knife',
        'type': 'tool',
        'icon': 'knife',
        'stack': 1,
        'durability': 100,
        'description': 'Essential for crafting and defense.',
        'rarity': 'common',
    },
    'fishing_rod': {
        'name': 'Fishing Rod',
        'type': 'tool',
        'icon': 'fishing_rod',
        'stack': 1,
        'durability': 50,
        'fishing_bonus': 0.3,
        'description': 'Greatly improves fishing success.',
        'rarity': 'uncommon',
    },
    'spear': {
        'name': 'Spear',
        'type': 'tool',
        'icon': 'spear',
        'stack': 1,
        'durability': 40,
        'fishing_bonus': 0.15,
        'defense_bonus': 0.4,
        'description': 'For fishing and fighting sharks.',
        'rarity': 'uncommon',
    },
    'water_catcher': {
        'name': 'Rain Catcher',
        'type': 'tool',
        'icon': 'water_catcher',
        'stack': 1,
        'durability': 30,
        'passive_water': 15,  # per night
        'description': 'Collects rain water automatically.',
        'rarity': 'uncommon',
    },
    'lighter': {
        'name': 'Lighter',
        'type': 'tool',
        'icon': 'lighter',
        'stack': 1,
        'durability': 30,
        'description': 'Needed for fire and signal fire.',
        'rarity': 'uncommon',
    },
    'flare': {
        'name': 'Flare Gun',
        'type': 'tool',
        'icon': 'flare',
        'stack': 1,
        'ammo': 3,
        'description': 'Signal for rescue. Limited uses.',
        'rarity': 'rare',
    },
    'binoculars': {
        'name': 'Binoculars',
        'type': 'tool',
        'icon': 'binoculars',
        'stack': 1,
        'durability': 100,
        'description': 'Spot ships and land from far away.',
        'rarity': 'rare',
    },
    'compass': {
        'name': 'Compass',
        'type': 'tool',
        'icon': 'compass',
        'stack': 1,
        'durability': 100,
        'description': 'Helps navigate. Increases rescue chance.',
        'rarity': 'uncommon',
    },
    'repair_kit': {
        'name': 'Repair Kit',
        'type': 'tool',
        'icon': 'repair_kit',
        'stack': 1,
        'uses': 3,
        'description': 'Repair raft damage.',
        'rarity': 'uncommon',
    },
    'shark_repellent': {
        'name': 'Shark Repellent',
        'type': 'tool',
        'icon': 'shark_repellent',
        'stack': 1,
        'uses': 3,
        'description': 'Keeps sharks away for one night.',
        'rarity': 'rare',
    },
    'container': {
        'name': 'Container',
        'type': 'material',
        'icon': 'container',
        'stack': 5,
        'description': 'For boiling water and making soup.',
        'rarity': 'common',
    },
    'fire': {
        'name': 'Fire',
        'type': 'tool',
        'icon': 'fire',
        'stack': 1,
        'durability': 20,
        'description': 'Essential for cooking and purifying water.',
        'rarity': 'common',
    },

    # Materials
    'wood': {
        'name': 'Wood',
        'type': 'material',
        'icon': 'wood',
        'stack': 50,
        'description': 'Versatile crafting material.',
        'rarity': 'common',
    },
    'cloth': {
        'name': 'Cloth',
        'type': 'material',
        'icon': 'cloth',
        'stack': 30,
        'description': 'From clothing or debris.',
        'rarity': 'common',
    },
    'rope': {
        'name': 'Rope',
        'type': 'material',
        'icon': 'rope',
        'stack': 20,
        'description': 'Strong cordage.',
        'rarity': 'common',
    },
    'metal_scrap': {
        'name': 'Metal Scrap',
        'type': 'material',
        'icon': 'metal_scrap',
        'stack': 30,
        'description': 'Sharp, useful for tools.',
        'rarity': 'common',
    },
    'plastic_sheet': {
        'name': 'Plastic Sheet',
        'type': 'material',
        'icon': 'plastic_sheet',
        'stack': 10,
        'description': 'Waterproof. Good for water catcher.',
        'rarity': 'uncommon',
    },
    'tape': {
        'name': 'Duct Tape',
        'type': 'material',
        'icon': 'tape',
        'stack': 10,
        'description': 'Fixes anything.',
        'rarity': 'uncommon',
    },
    'chemicals': {
        'name': 'Chemicals',
        'type': 'material',
        'icon': 'chemicals',
        'stack': 5,
        'description': 'Rare. For advanced crafting.',
        'rarity': 'rare',
    },
    'electronics': {
        'name': 'Electronics',
        'type': 'material',
        'icon': 'electronics',
        'stack': 5,
        'description': 'From wreckage. Rare.',
        'rarity': 'rare',
    },
    'bones': {
        'name': 'Bones',
        'type': 'material',
        'icon': 'bones',
        'stack': 20,
        'description': 'From fish or birds. Crafting material.',
        'rarity': 'common',
    },

    # Special / Quest items
    'distress_signal': {
        'name': 'Distress Signal',
        'type': 'special',
        'icon': 'signal',
        'stack': 1,
        'description': 'ACTIVATE TO CALL FOR RESCUE.',
        'rarity': 'legendary',
    },
    'map_fragment': {
        'name': 'Map Fragment',
        'type': 'special',
        'icon': 'map_fragment',
        'stack': 4,
        'description': 'Piece of a map. Collect all 4.',
        'rarity': 'rare',
    },
    'captain_log': {
        'name': "Captain's Log",
        'type': 'special',
        'icon': 'log',
        'stack': 1,
        'description': 'Reveals the true ending path.',
        'rarity': 'legendary',
    },
    'mysterious_artifact': {
        'name': 'Mysterious Artifact',
        'type': 'special',
        'icon': 'artifact',
        'stack': 1,
        'description': 'Ancient object. Purpose unknown.',
        'rarity': 'legendary',
    },
}

# Events database
EVENTS = {
    # Day events
    'calm_seas': {
        'name': 'Calm Seas',
        'type': 'day',
        'text': 'The ocean is eerily calm. The water is like glass.',
        'choices': [
            {'text': 'Rest and conserve energy', 'effects': {'energy': 15, 'time': 3}},
            {'text': 'Fish while waters are calm', 'effects': {'fishing_bonus': 0.2, 'time': 2}},
            {'text': 'Search for debris', 'effects': {'loot_chance': 0.4, 'time': 3}},
        ],
        'weight': 30,
    },
    'fish_school': {
        'name': 'School of Fish',
        'type': 'day',
        'text': 'A massive school of fish surrounds the raft! Easy pickings.',
        'choices': [
            {'text': 'Catch as many as you can', 'effects': {'fish_raw': 3, 'time': 2, 'energy': -10}},
            {'text': 'Use a net (if you have one)', 'effects': {'require': 'rope', 'fish_raw': 5, 'time': 1, 'energy': -5}},
            {'text': 'Observe them', 'effects': {'sanity': 5, 'time': 1}},
        ],
        'weight': 20,
    },
    'debris_field': {
        'name': 'Debris Field',
        'type': 'day',
        'text': 'You drift through a field of wreckage. Useful materials float by.',
        'choices': [
            {'text': 'Gather everything', 'effects': {'wood': 3, 'cloth': 2, 'plastic_sheet': 1, 'time': 3, 'energy': -15}},
            {'text': 'Be selective', 'effects': {'wood': 1, 'metal_scrap': 1, 'time': 2, 'energy': -8}},
            {'text': 'Ignore it', 'effects': {}},
        ],
        'weight': 15,
    },
    'seagull_visit': {
        'name': 'Seagull Visitor',
        'type': 'day',
        'text': 'A seagull lands on your raft. It eyes your supplies.',
        'choices': [
            {'text': 'Shore it away', 'effects': {}},
            {'text': 'Share some food', 'effects': {'fish_raw': -1, 'sanity': 5}},
            {'text': 'Catch it', 'effects': {'seabird_meat': 1, 'sanity': -10, 'health': -5}},
        ],
        'weight': 15,
    },
    'rain_storm': {
        'name': 'Rain Storm',
        'type': 'day',
        'text': 'Dark clouds gather. Fresh water falls from the sky!',
        'choices': [
            {'text': 'Collect with everything you have', 'effects': {'water_rain': 5, 'time': 2}},
            {'text': 'Use water catcher', 'effects': {'require': 'water_catcher', 'water_rain': 8, 'time': 1}},
            {'text': 'Just drink', 'effects': {'thirst': 30, 'time': 1}},
        ],
        'weight': 20,
    },
    'ship_sighting': {
        'name': 'Distant Ship',
        'type': 'day',
        'text': 'A ship on the horizon! Too far to see you clearly.',
        'choices': [
            {'text': 'Light signal fire', 'effects': {'require': 'signal_fire', 'rescue_chance': 0.8, 'wood': -5, 'cloth': -2}},
            {'text': 'Fire flare gun', 'effects': {'require': 'flare', 'rescue_chance': 0.6, 'flare_ammo': -1}},
            {'text': 'Wave and shout', 'effects': {'rescue_chance': 0.05, 'energy': -10, 'sanity': -5}},
            {'text': 'Use mirror/binoculars', 'effects': {'require': 'binoculars', 'rescue_chance': 0.3}},
        ],
        'weight': 10,
    },
    'whale_sighting': {
        'name': 'Whale Sighting',
        'type': 'day',
        'text': 'A massive whale breaches nearby. Awe-inspiring.',
        'choices': [
            {'text': 'Watch in wonder', 'effects': {'sanity': 15}},
            {'text': 'Try to harvest (spear needed)', 'effects': {'require': 'spear', 'seabird_meat': 5, 'bones': 10, 'health': -20, 'sanity': -20}},
            {'text': 'Pray', 'effects': {'sanity': 10}},
        ],
        'weight': 5,
    },
    'flying_fish': {
        'name': 'Flying Fish',
        'type': 'day',
        'text': 'Fish leap onto your raft! Free food.',
        'choices': [
            {'text': 'Grab them all', 'effects': {'fish_raw': 2, 'energy': -5}},
            {'text': 'Eat one raw', 'effects': {'hunger': 15, 'health': -5}},
        ],
        'weight': 10,
    },

    # Night events
    'shark_circle': {
        'name': 'Shark Circling',
        'type': 'night',
        'text': 'Fins cut through the moonlight. Sharks circle the raft.',
        'choices': [
            {'text': 'Stay perfectly still', 'effects': {'sanity': -10, 'health': 0}},
            {'text': 'Poke with spear', 'effects': {'require': 'spear', 'sanity': -5, 'health': -5, 'shark_deterred': True}},
            {'text': 'Use repellent', 'effects': {'require': 'shark_repellent', 'sanity': 5, 'uses': -1, 'shark_deterred': True}},
            {'text': 'Throw food as distraction', 'effects': {'fish_raw': -2, 'sanity': -5}},
        ],
        'weight': 30,
    },
    'storm_night': {
        'name': 'Night Storm',
        'type': 'night',
        'text': 'Waves crash over the raft. The sea tries to claim you.',
        'choices': [
            {'text': 'Hold on tight', 'effects': {'health': -15, 'energy': -20, 'sanity': -15}},
            {'text': 'Use rope to secure yourself', 'effects': {'require': 'rope', 'health': -5, 'energy': -10, 'sanity': -5}},
            {'text': 'Bail water frantically', 'effects': {'health': -10, 'energy': -30, 'sanity': -10, 'raft_damage': -1}},
        ],
        'weight': 20,
    },
    'strange_lights': {
        'name': 'Strange Lights',
        'type': 'night',
        'text': 'Bioluminescent creatures glow beneath the water. Hypnotic.',
        'choices': [
            {'text': 'Stare into the depths', 'effects': {'sanity': -15, 'reveal': 'artifact_chance'}},
            {'text': 'Look away', 'effects': {'sanity': 5}},
            {'text': 'Try to catch one', 'effects': {'health': -5, 'sanity': -5, 'mysterious_artifact': 1}},
        ],
        'weight': 10,
    },
    'nightmares': {
        'name': 'Nightmares',
        'type': 'night',
        'text': 'Sleep brings visions of drowning. You wake exhausted.',
        'choices': [
            {'text': 'Try to sleep again', 'effects': {'energy': 10, 'sanity': -10}},
            {'text': 'Stay awake', 'effects': {'energy': -10, 'sanity': 5}},
            {'text': 'Take painkillers', 'effects': {'require': 'painkillers', 'energy': 15, 'sanity': 10, 'painkillers': -1}},
        ],
        'weight': 25,
    },
    'phantom_ship': {
        'name': 'Phantom Ship',
        'type': 'night',
        'text': 'A ghostly vessel passes in the fog. It makes no sound.',
        'choices': [
            {'text': 'Call out to it', 'effects': {'sanity': -20, 'captain_log_chance': 0.3}},
            {'text': 'Hide', 'effects': {'sanity': -5}},
            {'text': 'Signal with light', 'effects': {'require': 'lighter', 'sanity': -10, 'rescue_chance': 0.1}},
        ],
        'weight': 5,
    },
    'cold_night': {
        'name': 'Bitter Cold',
        'type': 'night',
        'text': 'Temperature drops. Hypothermia threatens.',
        'choices': [
            {'text': 'Huddle for warmth', 'effects': {'health': -5, 'energy': -5}},
            {'text': 'Burn wood for fire', 'effects': {'require': 'wood', 'wood': -3, 'health': 5, 'energy': 5}},
            {'text': 'Wrap in cloth', 'effects': {'require': 'cloth', 'cloth': -1, 'health': 0, 'energy': 0}},
        ],
        'weight': 15,
    },

    # Special events
    'message_bottle': {
        'name': 'Message in a Bottle',
        'type': 'special',
        'text': 'A sealed bottle washes up. A note inside...',
        'choices': [
            {'text': 'Read it', 'effects': {'map_fragment': 1, 'sanity': 5}},
            {'text': 'Ignore it', 'effects': {}},
        ],
        'weight': 5,
    },
    'crate_supply': {
        'name': 'Supply Crate',
        'type': 'special',
        'text': 'A military supply crate floats by! Locked but intact.',
        'choices': [
            {'text': 'Pry open (knife needed)', 'effects': {'require': 'knife', 'canned_food': 2, 'water_purified': 2, 'bandages': 1, 'tape': 1}},
            {'text': 'Smash open', 'effects': {'canned_food': 1, 'water_purified': 1, 'health': -5}},
            {'text': 'Save for later', 'effects': {}},
        ],
        'weight': 5,
    },
    'abandoned_raft': {
        'name': 'Abandoned Raft',
        'type': 'special',
        'text': 'Another raft, empty. Someone was here recently.',
        'choices': [
            {'text': 'Search thoroughly', 'effects': {'wood': 5, 'cloth': 3, 'knife': 1, 'captain_log_chance': 0.2, 'sanity': -10}},
            {'text': 'Take only essentials', 'effects': {'wood': 2, 'water_purified': 1}},
            {'text': 'Leave it be', 'effects': {'sanity': 5}},
        ],
        'weight': 5,
    },
    'island_sighting': {
        'name': 'Land Sighted!',
        'type': 'special',
        'text': 'An island on the horizon! But the current pulls away.',
        'choices': [
            {'text': 'Paddle with all strength', 'effects': {'energy': -50, 'health': -20, 'escape_chance': 0.3}},
            {'text': 'Build sail (wood + cloth)', 'effects': {'require': {'wood': 10, 'cloth': 5}, 'escape_chance': 0.7, 'time': 5}},
            {'text': 'Signal fire', 'effects': {'require': 'signal_fire', 'rescue_chance': 0.9}},
            {'text': 'Watch it disappear', 'effects': {'sanity': -20}},
        ],
        'weight': 3,
    },
}

# Starting inventory
STARTING_INVENTORY = {
    'knife': 1,
    'water_salt': 5,
    'canned_food': 2,
    'wood': 5,
    'cloth': 3,
    'container': 1,
    'lighter': 1,
}

# Raft upgrades
RAFT_UPGRADES = {
    'reinforced_hull': {
        'name': 'Reinforced Hull',
        'cost': {'wood': 10, 'metal_scrap': 5, 'rope': 3},
        'effect': 'Reduces storm damage by 50%',
        'max_hp_bonus': 20,
    },
    'shelter': {
        'name': 'Shelter',
        'cost': {'wood': 8, 'cloth': 5, 'rope': 2},
        'effect': 'Reduces cold damage, restores energy while sleeping',
        'energy_sleep_bonus': 10,
    },
    'storage': {
        'name': 'Storage Chest',
        'cost': {'wood': 5, 'metal_scrap': 3, 'rope': 1},
        'effect': '+10 inventory slots',
        'inventory_bonus': 10,
    },
    'fishing_rack': {
        'name': 'Fishing Rack',
        'cost': {'wood': 6, 'rope': 3, 'metal_scrap': 2},
        'effect': 'Passive fishing while doing other tasks',
        'passive_fish_per_day': 1,
    },
    'water_tank': {
        'name': 'Water Tank',
        'cost': {'plastic_sheet': 3, 'metal_scrap': 5, 'rope': 2},
        'effect': 'Stores 50 water, auto-collects rain',
        'water_capacity': 50,
    },
    'signal_tower': {
        'name': 'Signal Tower',
        'cost': {'wood': 15, 'cloth': 5, 'electronics': 2, 'chemicals': 1},
        'effect': 'Greatly increases rescue chance',
        'rescue_chance_bonus': 0.4,
    },
}