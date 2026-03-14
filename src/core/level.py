import logging
from pathlib import Path
from pygame import Rect
from core.brick import Brick
import sys
import os

class Level:
    def __init__(self, level, screen_width, screen_height, config):
        self.config = config

        if getattr(sys, 'frozen', False):
            base_path = Path(sys._MEIPASS)
        else:
            current_file = Path(__file__).resolve()
            base_path = current_file.parents[2]

        self.logger = logging.getLogger(__class__.__name__)
        self.levels_dir = base_path / "assets" / "levels"
        self.level_file = self.levels_dir / f"level-{level}.txt"
        self.width = screen_width
        self.height = screen_height
    
    def load_level(self):
        bricks = []
        data = []

        if not self.level_file.exists():
            self.logger.warning(f"Warning: {self.level_file} not found.")
            return None

        with open(self.level_file, 'r', encoding='utf-8') as f:
            for line in f:
                row = line.strip().split(',')
                data.append(row)
        self.logger.debug(f"Loaded {data}")

        brick_width = self.width // len(data[0])
        brick_height = (self.height // 2) // len(data)

        for i,row in enumerate(data):
            for j,col in enumerate(row):
                if col != '0': # 0 is a blank space, not a real brick
                    new_rect = Rect(j * brick_width, i * brick_height, brick_width - 2, brick_height - 2)
                    new_brick = Brick(col, self.config)
                    new_brick.place_brick(new_rect)
                    bricks.append(new_brick)
        return bricks