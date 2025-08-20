import json
from pathlib import Path


class SaveSystem:

    def __init__(self):
        self.save_file = "game_save.json"

    def save_game(self, current_node, last_node):
        data = {
            "current": current_node,
            "last": last_node
        }
        with open(self.save_file, 'w') as f:
            json.dump(data, f)

    def load_game(self):
        with open(self.save_file, 'r') as f:
            return json.load(f)

    def has_save(self):
        return Path(self.save_file).exists()


    def delete_save(self):
            Path(self.save_file).unlink()