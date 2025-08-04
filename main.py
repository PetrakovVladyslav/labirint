import pygame
import sys
from pathlib import Path

from constants import *
from save_system import SaveSystem
from maze_data import create_maze_nodes


class MazeGame:

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Лабиринт")
        self.clock = pygame.time.Clock()

        self.background = None
        self.dog_image = None
        self.messages = {}

        self.load_images()

        self.save_system = SaveSystem()

        self.running = True
        self.current_node = "A"
        self.last_node = None
        self.game_state = STATE_SAVE_MENU if self.save_system.has_save() else STATE_PLAYING
        self.message = None

        self.nodes = create_maze_nodes()

        self.keys = {
            pygame.K_LEFT: "left",
            pygame.K_RIGHT: "right",
            pygame.K_UP: "up",
            pygame.K_DOWN: "down"
        }

    def load_images(self):
        try:
            base_path = Path(__file__).parent

            self.background = pygame.image.load(str(base_path / "maze2.jpg"))
            self.background = pygame.transform.scale(self.background, (SCREEN_WIDTH, SCREEN_HEIGHT))

            self.dog_image = pygame.image.load(str(base_path / "dog.png"))
            self.dog_image = pygame.transform.scale(self.dog_image, DOG_SIZE)

            self.messages = {}
            message_files = {
                "wrong_way": "ww.png",
                "victory": "victory.png",
                "crash": "crash.png",
                "scared": "scared.png"
            }

            for key, filename in message_files.items():
                self.messages[key] = pygame.image.load(str(base_path / filename))

        except Exception as e:
            print(f"Ошибка загрузки изображений: {e}")
            self.background = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            self.background.fill((100, 100, 100))

            self.dog_image = pygame.Surface(DOG_SIZE)
            self.dog_image.fill((255, 255, 0))

            self.messages = {}

    def move_player(self, direction):
        current = self.nodes[self.current_node]

        if current.can_go(direction):
            next_node_name = current.get_next(direction)

            if next_node_name == self.last_node:
                self.message = "scared"
                self.game_state = STATE_GAME_OVER
                return

            next_node = self.nodes[next_node_name]
            if next_node.type != NODE_NORMAL:
                self.save_system.save_game(self.current_node, self.last_node)

            self.last_node = self.current_node
            self.current_node = next_node_name

            if next_node.type == NODE_WRONG_WAY:
                self.message = "wrong_way"
                self.game_state = STATE_GAME_OVER
            elif next_node.type == NODE_VICTORY:
                self.message = "victory"
                self.game_state = STATE_GAME_OVER
                self.save_system.delete_save()
        else:
            self.save_system.save_game(self.current_node, self.last_node)
            self.message = "crash"
            self.game_state = STATE_GAME_OVER

    def restart_game(self):
        self.current_node = "A"
        self.last_node = None
        self.game_state = STATE_PLAYING
        self.message = None
        self.save_system.delete_save()

    def load_saved_game(self):
        save_data = self.save_system.load_game()
        if save_data:
            self.current_node = save_data.get("current", "A")
            self.last_node = save_data.get("last")
            self.game_state = STATE_PLAYING
            self.message = None
            self.save_system.delete_save()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            if event.type == pygame.KEYDOWN:
                if self.game_state == STATE_SAVE_MENU:
                    if event.key == pygame.K_y:  # Загрузить сохранение
                        self.load_saved_game()
                    elif event.key == pygame.K_n:  # Новая игра
                        self.save_system.delete_save()
                        self.restart_game()

                elif self.game_state == STATE_PLAYING:
                    if event.key in self.keys:
                        direction = self.keys[event.key]
                        self.move_player(direction)

                elif self.game_state == STATE_GAME_OVER:
                    if event.key == pygame.K_s and self.message in ["wrong_way", "crash", "scared"]:
                        self.load_saved_game()
                    elif event.key == pygame.K_r or event.key == pygame.K_SPACE:
                        self.restart_game()

    def draw_text(self, text, size, color, x, y):
        font = pygame.font.Font(None, size)
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect(center=(x, y))
        self.screen.blit(text_surface, text_rect)

    def draw_save_menu(self):
        self.screen.fill((50, 50, 50))

        self.draw_text("Найдено сохранение!", 60, (255, 255, 255), 500, 200)
        self.draw_text("Загрузить сохранение?", 40, (255, 255, 255), 500, 300)
        self.draw_text("Y - Да", 30, (0, 255, 0), 500, 400)
        self.draw_text("N - Нет (новая игра)", 30, (255, 0, 0), 500, 450)

    def draw_game(self):
        self.screen.blit(self.background, (0, 0))

        self.draw_text("Помоги Шарику найти косточку", 60, (0, 0, 0), 500, 60)

        current = self.nodes[self.current_node]
        dog_rect = self.dog_image.get_rect(center=(current.x, current.y))
        self.screen.blit(self.dog_image, dog_rect)

        if self.game_state == STATE_GAME_OVER and self.message:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(180)
            overlay.fill((128, 128, 128))
            self.screen.blit(overlay, (0, 0))

            if self.message in self.messages:
                msg_image = self.messages[self.message]
                msg_rect = msg_image.get_rect(center=(500, 300))
                self.screen.blit(msg_image, msg_rect)

            if self.message in ["wrong_way", "crash", "scared"]:
                self.draw_text("S - Загрузить сохранение", 30, (0, 255, 0), 500, 450)
                self.draw_text("R - Начать сначала", 30, (255, 255, 0), 500, 500)


    def draw(self):
        if self.game_state == STATE_SAVE_MENU:
            self.draw_save_menu()
        else:
            self.draw_game()

        pygame.display.flip()

    def run(self):
        while self.running:
            self.handle_events()
            self.draw()
            self.clock.tick(60)

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = MazeGame()
    game.run()