"""
Main game entry point for Don't Sleep With The Fishes 2D
"""
import pygame
import sys
import os
import random
import math

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS, GAME_TITLE, COLORS,
    SECONDS_PER_GAME_HOUR,
)
from core import GameState, Game, TimeOfDay
from ui import UIManager
from render import Renderer, AnimationManager, PixelArtGenerator


def main():
    # Initialize pygame
    pygame.init()
    # Skip audio in headless environments
    try:
        pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
    except pygame.error:
        pass  # No audio device available
    
    # Create game instance
    game = Game()
    
    # Create renderer and UI
    ui_manager = UIManager(game)
    game.ui_manager = ui_manager
    
    renderer = Renderer(game)
    renderer.init_display()
    
    animation_manager = AnimationManager(renderer)
    
    # Game loop
    running = True
    last_time = pygame.time.get_ticks() / 1000.0
    
    # Auto-save timer
    autosave_timer = 0
    autosave_interval = 60  # seconds
    
    # Key cooldowns
    key_cooldowns = {}
    cooldown_time = 0.2
    
    while running:
        current_time = pygame.time.get_ticks() / 1000.0
        dt = current_time - last_time
        last_time = current_time
        
        # Cap dt to prevent huge jumps
        dt = min(dt, 1.0 / 30.0)
        
        # Handle events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if game.state == GameState.PLAYING:
                        game.state = GameState.PAUSED
                        ui_manager.set_state(GameState.PAUSED)
                    elif game.state == GameState.PAUSED:
                        game.state = GameState.PLAYING
                        ui_manager.set_state(GameState.PLAYING)
                    elif game.state in (GameState.INVENTORY, GameState.CRAFTING, GameState.SETTINGS, GameState.SLEEPING):
                        ui_manager.set_state(GameState.PLAYING)
                elif event.key == pygame.K_F5:
                    if game.save_game(0):
                        game.add_message("Game saved!", COLORS['text_green'])
                    else:
                        game.add_message("Save failed!", COLORS['text_red'])
                elif event.key == pygame.K_F9:
                    if game.load_game(0):
                        game.add_message("Game loaded!", COLORS['text_green'])
                        ui_manager.update_hud()
                        ui_manager.update_inventory()
                        ui_manager.update_crafting()
                    else:
                        game.add_message("No save found!", COLORS['text_red'])
            
            # Let UI handle events
            ui_manager.handle_event(event)
        
        # Handle continuous key presses for gameplay
        keys = pygame.key.get_pressed()
        
        if game.state == GameState.PLAYING:
            # Quick action keys with cooldown
            actions = [
                (pygame.K_f, 'fish'),
                (pygame.K_w, 'collect_water'),
                (pygame.K_p, 'purify_water'),
                (pygame.K_c, 'craft'),
                (pygame.K_i, 'inventory'),
                (pygame.K_u, 'upgrades'),
                (pygame.K_s, 'sleep'),
            ]
            
            for key, action in actions:
                if keys[key]:
                    if key not in key_cooldowns or current_time - key_cooldowns[key] > cooldown_time:
                        key_cooldowns[key] = current_time
                        
                        if action == 'fish':
                            result = game.go_fishing()
                            if result['success']:
                                game.add_message(f"Caught fish!", COLORS['text_green'])
                                caught = result['catch'].get('fish_raw', 0)
                                if caught > 0:
                                    animation_manager.add_floating_text(
                                        SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50,
                                        f"+{caught} Fish", COLORS['text_green']
                                    )
                            else:
                                game.add_message("No luck fishing...", COLORS['text_gray'])
                        elif action == 'collect_water':
                            result = game.collect_water()
                            if result['success']:
                                game.add_message(f"Collected {result['water_collected']} salt water", COLORS['water_blue'])
                            else:
                                game.add_message(result['reason'], COLORS['text_red'])
                        elif action == 'purify_water':
                            result = game.purify_water()
                            if result['success']:
                                game.add_message("Water purified!", COLORS['text_green'])
                                animation_manager.add_heal_effect(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
                            else:
                                game.add_message(result['reason'], COLORS['text_red'])
                        elif action == 'craft':
                            ui_manager.set_state(GameState.CRAFTING)
                        elif action == 'inventory':
                            ui_manager.set_state(GameState.INVENTORY)
                        elif action == 'upgrades':
                            game.add_message("Raft upgrades: Open crafting menu (C)", COLORS['text_blue'])
                        elif action == 'sleep':
                            # Check if it's night or player is tired
                            if game.time_manager.is_night or game.player.get_stat('energy') < 50:
                                game.state = GameState.SLEEPING
                                # Process sleep (8 hours)
                                game.player.sleep(8)
                                game.time_manager.advance_hours(8)
                                game.add_message("You slept for 8 hours.", COLORS['text_blue'])
                                game.player.days_survived = game.time_manager.current_day - 1
                            else:
                                game.add_message("You're not tired enough to sleep.", COLORS['text_gray'])
        
        # Update game logic
        if game.state == GameState.PLAYING:
            game.update(dt)
            
            # Update background based on time of day
            renderer.update_background(game.time_manager.time_of_day)
            
            # Update renderer effects
            renderer.update_particles(dt)
            renderer.update_shake(dt)
            renderer.update_bg_transition(dt)
            
            # Update animations
            animation_manager.update(dt)
        
        # Update UI
        ui_manager.update(dt)
        
        # Auto-save
        if game.settings.get('auto_save', True):
            autosave_timer += dt
            if autosave_timer >= autosave_interval:
                game.save_game(0)
                autosave_timer = 0
        
        # Render
        renderer.draw()
        animation_manager.draw(renderer.screen, renderer.font_manager)
        
        # Cap frame rate
        renderer.clock.tick(FPS)
    
    # Cleanup
    pygame.quit()
    sys.exit()


if __name__ == '__main__':
    main()