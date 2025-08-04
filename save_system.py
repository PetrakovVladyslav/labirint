import json
from pathlib import Path


class SaveSystem:

    def __init__(self):
        self.save_file = "game_save.json"

    def save_game(self, current_node, last_node):
        try:
            data = {
                "current": current_node,
                "last": last_node
            }
            with open(self.save_file, 'w') as f:
                json.dump(data, f)
            return True
        except:
            return False

    def load_game(self):
        try:
            with open(self.save_file, 'r') as f:
                return json.load(f)
        except:
            return None

    def has_save(self):
        try:
            return Path(self.save_file).exists()
        except:
            return False

    def delete_save(self):
        try:
            Path(self.save_file).unlink()
        except:
            pass