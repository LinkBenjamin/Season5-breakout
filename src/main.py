import logging
import json
import pygame
import sys
import os
from screens.menu import MainMenu
from screens.game_window import GameWindow
from screens.win_screen import WinScreen
from screens.load_window import FileDialog

CONFIG_FILE_PATH = "app_config.json"
logger = None

def configure_logging(config):
    l = logging.getLevelName(logging._nameToLevel.get(config.get("level","DEBUG").upper(), logging.DEBUG))

    file = config.get("file",None)

    handlerz = [logging.StreamHandler(sys.stdout)]

    if file:
        handlerz.append(logging.FileHandler(file, mode='a'))

    logging.basicConfig(
        level=l,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=handlerz
    )

def load_app_config(filename):
    with open(filename, 'r', encoding='utf-8') as f:
        config = json.load(f)
    
    # If running in PyInstaller, fix asset paths to use the
    # bundled data directory
    if getattr(sys, 'frozen', False):
        _fix_asset_paths(config, sys._MEIPASS)

    return config

def _fix_asset_paths(obj, base_path):
    if isinstance(obj, dict):
        for key, value in obj.items():
            if isinstance(value, str) and value.startswith('assets/'):
                obj[key] = os.path.join(base_path, value)
            elif isinstance(value, (dict, list)):
                _fix_asset_paths(value, base_path)
    elif isinstance(obj,list):
        for i, item in enumerate(obj):
            if isinstance(item,str) and item.startswith('assets/'):
                obj[i] = os.path.join(base_path,item)
            elif isinstance(item, (dict, list)):
                _fix_asset_paths(item, base_path)

def main_menu_screen(screen, config):
    """
    Creates the Menu instance and waits for a choice.
    """
    menu = MainMenu(screen, config)
    response = menu.run() # This blocks until a choice is made
    return response

def play_game_screen(screen, config, data=None):
    """
    Creates the game play screen and allows the player to play.
    """
    game = GameWindow(screen, config, data)
    response = game.run() # This blocks until the game ends, either via save or game-over
    return response

def show_win_screen(screen, config):
    win = WinScreen(screen, config)
    response = win.run()
    return response

def load_game():
    fd = FileDialog()
    path = fd.open_file(title="Load Game", filetypes=[("Save Files", "*.save"),("All Files", "*.*")])
    data = None
    if path:
        with open(path, "r", encoding='utf-8') as f:
            data = f.read()
    number = None
    if data:
        try:
            number = int(data)
        except ValueError:
            print("Failed to read file data.")
            number = 1
    return number

def main():
    game_playing = True

    config_path = CONFIG_FILE_PATH
    if getattr(sys,'frozen', False):
        config_path = os.path.join(sys._MEIPASS, CONFIG_FILE_PATH)

    config = load_app_config(config_path)
    configure_logging(config.get("logging"))

    logger = logging.getLogger("main")
    logger.info("Config loaded and logging initialized.")
    logger.debug(config.get("logging"))

    pygame.init()
    swidth = config.get('app',{}).get('screen_width',400)
    sheight = config.get('app',{}).get('screen_height',400)
    screen = pygame.display.set_mode((swidth, sheight))
    pygame.display.set_caption(config.get('app',{}).get('name'))
    while game_playing:
        logger.debug("Game loop started.")
        menu_selection = main_menu_screen(screen, config)
        logger.debug(f"Menu Selection: {menu_selection}")

        response = ''

        match menu_selection:
            case 'new':
                logger.debug("Matched 'new'")
                response = play_game_screen(screen, config)
                if 'WIN' in response:
                    show_win_screen(screen, config)
            case 'load':
                logger.debug("Matched 'load'")
                data = load_game()
                if data:
                    response = play_game_screen(screen=screen, config=config, data=data)
                    if 'WIN' in response:
                        show_win_screen(screen, config)
            case 'quit':
                logger.debug("Matched 'quit'")
                game_playing = False

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()