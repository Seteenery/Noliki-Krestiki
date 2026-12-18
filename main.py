import sys
import subprocess
from pathlib import Path
try:
    import pygame as pg
except ImportError:
    libs_dir = Path(__file__).parent / "libs"
    subprocess.check_call([
        sys.executable, "-m", "pip", "install",
        "--user", "--no-index", f"--find-links={libs_dir}", "pygame"
    ])
    import pygame as pg

from code.settings import (
    WIDTH, HEIGHT, FPS, TITLE, BG_COLOR, LINE_COLOR, TXT_COLOR, DESC_COLOR,
    GRID_MODES, RULE_MODES, LINE_DOWN_COLOR, current_mode_option, game_mode_option,
    FONT, SIZE_FONT, SIZE_DESC_FONT, COLOR_X, COLOR_0, COLOR_PLAYER_CELL_X, COLOR_PLAYER_CELL_0
)
from code.game_logic import GameLogic
from code.ai import TicTacToeAI


class Game:
    def __init__(self):  # при запуске
        pg.init()  # инициализация pg
        self.screen = pg.display.set_mode((WIDTH, HEIGHT), pg.RESIZABLE)  # отрисовка окна
        pg.display.set_caption(TITLE)  # вывод названия окна
        self.clock = pg.time.Clock()  # отслеживание времени и FPS
        self.running = True  # переключатель состояния игры
        self.font = pg.font.Font(FONT, SIZE_FONT)
        self.desc_font = pg.font.Font(FONT, SIZE_DESC_FONT)

        self.state = "MENU"

        # Режим игры (поле, правила и PvP/PvE)
        self.current_mode = current_mode_option  # размер поля
        self.rule_index = 0  # индекс выбранного режима в RULE_MODES[self.current_mode]
        self.game_modes = ["PvP", "PvE_normal", "PvE_easy"]
        self.game_mode_index = self.game_modes.index(game_mode_option) if game_mode_option in self.game_modes else 0
        self.game_mode = self.game_modes[self.game_mode_index]
        self.apply_grid_settings()

        # Кнопки лаунчера
        self.btn_grid_rect = pg.Rect(0, 0, 340, 46)
        self.btn_rule_rect = pg.Rect(0, 0, 340, 46)
        self.btn_mode_rect = pg.Rect(0, 0, 340, 46)
        self.btn_start_rect = pg.Rect(0, 0, 340, 56)

        # Логика и ИИ
        self.logic = GameLogic()
        self.ai = TicTacToeAI(ai_symbol="x", difficulty="normal")
        self.ai_move_time = 0  # таймер небольшой паузы перед ходом бота

        self.player_cell = 1
        self.winner = "n"

    def get_current_rule(self):
        return RULE_MODES[self.current_mode][self.rule_index]

    def apply_grid_settings(self):
        self.cell_size = GRID_MODES[self.current_mode]["cell_size"]
        self.line_count = GRID_MODES[self.current_mode]["line_count"]

    def start_new_match(self):
        rule = self.get_current_rule()
        self.logic.reset(self.current_mode, rule["id"])
        self.winner = "n"
        self.player_cell = 1
        self.ai_move_time = 0

    def run(self):  # запускает бесконечный игровой цикл
        while self.running:  # сам цикл
            self.handle_events()  # проверка различных событий (того что нажал игрок)
            self.update()  # обновление логики (в том числе ход бота)
            self.draw()  # отрисовка кадра
            self.clock.tick(FPS)  # устанавливает лимит FPS

        pg.quit()  # если переключатель выключается - выключает процессы pg
        sys.exit()  # закрывает сам процесс программы

    def update(self):
        if (
            self.state == "GAME"
            and self.game_mode.startswith("PvE")
            and self.winner == "n"
            and self.logic.current_turn == self.ai.ai_symbol
        ):
            if pg.time.get_ticks() >= self.ai_move_time:
                self.make_bot_move()

    def handle_events(self):  # проверка событий (нажатий клавиш)
        for event in pg.event.get():  # собирает список из всего что сделал игрок
            if event.type == pg.QUIT:  # если закрывается окно, выключает игру
                self.running = False

            if self.state == "MENU":
                self.handle_events_menu(event)
            elif self.state == "GAME":
                self.handle_events_game(event)

    def handle_events_menu(self, event):  # проверка событий в меню
        if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:  # ЛКМ
            mouse_pos = event.pos

            if self.btn_grid_rect.collidepoint(mouse_pos):
                modes = list(GRID_MODES.keys())
                next_index = (modes.index(self.current_mode) + 1) % len(modes)
                self.current_mode = modes[next_index]
                self.rule_index = 0
                self.apply_grid_settings()

            elif self.btn_rule_rect.collidepoint(mouse_pos):
                rules = RULE_MODES[self.current_mode]
                self.rule_index = (self.rule_index + 1) % len(rules)

            elif self.btn_mode_rect.collidepoint(mouse_pos):
                self.game_mode_index = (self.game_mode_index + 1) % len(self.game_modes)
                self.game_mode = self.game_modes[self.game_mode_index]
                self.ai.difficulty = "easy" if self.game_mode == "PvE_easy" else "normal"

            elif self.btn_start_rect.collidepoint(mouse_pos):
                self.start_new_match()
                self.state = "GAME"

    def handle_events_game(self, event):  # проверка событий (нажатий клавиш) в игре
        if event.type != pg.KEYDOWN:
            return
        if event.key == pg.K_ESCAPE:
            self.state = "MENU"
            return

        if event.key == pg.K_r:
            self.start_new_match()
            return

        if self.winner != "n":
            return

        # В режиме PvE не даём игроку управлять во время хода бота
        if self.game_mode.startswith("PvE") and self.logic.current_turn == self.ai.ai_symbol:
            return

        n = self.current_mode
        pos = self.player_cell.bit_length() - 1
        row, col = divmod(pos, n)

        if self.logic.current_turn == "0":
            if event.key == pg.K_SPACE:
                self.winner = self.logic.set_bitboard(pos)
                if self.game_mode.startswith("PvE") and self.winner == "n" and self.logic.current_turn == self.ai.ai_symbol:
                    self.ai_move_time = pg.time.get_ticks() + 300
                return
            if event.key == pg.K_w:
                row = (row - 1) % n
            elif event.key == pg.K_a:
                col = (col - 1) % n
            elif event.key == pg.K_s:
                row = (row + 1) % n
            elif event.key == pg.K_d:
                col = (col + 1) % n

        elif self.logic.current_turn == "x" and self.game_mode == "PvP":
            if event.key in (pg.K_RSHIFT, pg.K_KP0):
                self.winner = self.logic.set_bitboard(pos)
                return
            if event.key in (pg.K_i, pg.K_KP8, pg.K_UP):
                row = (row - 1) % n
            elif event.key in (pg.K_j, pg.K_KP4, pg.K_LEFT):
                col = (col - 1) % n
            elif event.key in (pg.K_k, pg.K_KP5, pg.K_DOWN):
                row = (row + 1) % n
            elif event.key in (pg.K_l, pg.K_KP6, pg.K_RIGHT):
                col = (col + 1) % n

        self.player_cell = 1 << (row * n + col)

    def make_bot_move(self):  # связь между файлом ИИ и кодом
        best_pos = self.ai.get_best_move(self.logic)
        if best_pos is not None:
            self.winner = self.logic.set_bitboard(best_pos)
            self.player_cell = 1 << best_pos

    def draw_wrapped_text(self, text, font, color, center_x, start_y, max_width):
        """Отрисовывает текст с автоматическим переносом строк по ширине."""
        words = text.split(" ")
        lines = []
        current_line = ""

        for word in words:
            test_line = f"{current_line} {word}".strip()
            if font.size(test_line)[0] <= max_width:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                current_line = word
        if current_line:
            lines.append(current_line)

        line_height = font.get_linesize()
        for i, line in enumerate(lines):
            surf = font.render(line, True, color)
            rect = surf.get_rect(center=(center_x, start_y + i * line_height))
            self.screen.blit(surf, rect)

    def draw_menu(self):  # рисует меню
        current_w, current_h = self.screen.get_size()
        center_x = current_w // 2

        self.btn_grid_rect.center = (center_x, current_h // 2 - 150)
        self.btn_rule_rect.center = (center_x, current_h // 2 - 90)
        self.btn_mode_rect.center = (center_x, current_h // 2 - 30)
        self.btn_start_rect.center = (center_x, current_h // 2 + 45)

        title_surf = self.font.render("НАСТРОЙКИ ИГРЫ", True, TXT_COLOR)
        self.screen.blit(title_surf, title_surf.get_rect(center=(center_x, current_h // 2 - 220)))

        def draw_button(rect, text, color, color_txt):
            pg.draw.rect(self.screen, color, rect, border_radius=10)
            pg.draw.rect(self.screen, LINE_COLOR, rect, width=3, border_radius=10)
            txt_surf = self.font.render(text, True, color_txt)
            self.screen.blit(txt_surf, txt_surf.get_rect(center=rect.center))

        current_rule = self.get_current_rule()
        mode_labels = {
            "PvP": "PvP (2 игрока)",
            "PvE_normal": "PvE (Обычный)",
            "PvE_easy": "PvE (Лёгкий)"
        }
        mode_label = mode_labels[self.game_mode]


        draw_button(self.btn_grid_rect, f"Поле: {self.current_mode}x{self.current_mode}", BG_COLOR, TXT_COLOR)
        draw_button(self.btn_rule_rect, f"Режим: {current_rule['name']}", BG_COLOR, TXT_COLOR)
        draw_button(self.btn_mode_rect, f"Игра: {mode_label}", BG_COLOR, TXT_COLOR)
        draw_button(self.btn_start_rect, "ИГРАТЬ", LINE_DOWN_COLOR, TXT_COLOR)

        # Рамка и описание выбранного режима под кнопкой ИГРАТЬ
        desc_box = pg.Rect(0, 0, min(current_w - 40, 420), 85)
        desc_box.center = (center_x, current_h // 2 + 140)
        pg.draw.rect(self.screen, (40, 40, 40), desc_box, border_radius=8)
        pg.draw.rect(self.screen, (70, 70, 70), desc_box, width=2, border_radius=8)

        self.draw_wrapped_text(
            current_rule["desc"],
            self.desc_font,
            DESC_COLOR,
            center_x,
            desc_box.top + 24,
            desc_box.width - 24
        )
    def draw_grid(self):  # рисует игровую сетку в зависимости от режима
        current_w, current_h = self.screen.get_size()  # реальные размеры окна
        self.min_size_window = min(current_w, (current_h - 100))
        self.middle_width_window = (current_w - self.min_size_window) // 2
        self.current_cell_size = (self.min_size_window - 50) // self.cell_size

        for i in range(1, self.line_count + 1):
            pos = (i * self.current_cell_size) + 25
            pg.draw.line(self.screen, LINE_COLOR, (self.middle_width_window + pos, 25), (self.middle_width_window + pos, self.min_size_window - 25), 5)
            pg.draw.line(self.screen, LINE_COLOR, (self.middle_width_window + 25, pos), (self.middle_width_window + self.min_size_window - 25, pos), 5)

        pg.draw.line(self.screen, LINE_DOWN_COLOR, (self.middle_width_window + 10, self.min_size_window), (self.middle_width_window + self.min_size_window - 10, self.min_size_window), 5)

    def draw_object(self):
        for w in range(0, self.current_mode):
            for h in range(0, self.current_mode):
                pos_fact = w + h * self.current_mode
                pos_board = 1 << pos_fact
                pos_x = (w * self.current_cell_size) + 25
                pos_y = (h * self.current_cell_size) + 25
                add_size = self.current_cell_size * 0.1
                if pos_board & self.logic.bitboard_x:
                    pg.draw.line(self.screen, COLOR_X, (self.middle_width_window + pos_x + add_size, pos_y + add_size), (self.middle_width_window + pos_x + self.current_cell_size - add_size, pos_y + self.current_cell_size - add_size), 3)
                    pg.draw.line(self.screen, COLOR_X, (self.middle_width_window + pos_x + self.current_cell_size - add_size, pos_y + add_size), (self.middle_width_window + pos_x + add_size, pos_y + self.current_cell_size - add_size), 3)
                if pos_board & self.logic.bitboard_0:
                    pg.draw.ellipse(self.screen, COLOR_0, (self.middle_width_window + pos_x + add_size*2, pos_y + add_size, self.current_cell_size - add_size*4, self.current_cell_size - add_size*2), 3)


    def draw_player_cell(self): # рисует обводку ячейки для выбора куда поставить 0 и X
        if self.game_mode.startswith("PvE") and self.logic.current_turn == self.ai.ai_symbol and self.winner == "n":
            return
        for w in range(0, self.current_mode):
            for h in range(0, self.current_mode):
                pos_fact = w + h * self.current_mode
                pos_board = 1 << pos_fact
                pos_x = (w * self.current_cell_size) + 23
                pos_y = (h * self.current_cell_size) + 23
                if (pos_board & self.player_cell) and (self.logic.current_turn == "0"):
                    pg.draw.rect(self.screen, COLOR_PLAYER_CELL_0, (self.middle_width_window + pos_x, pos_y, self.current_cell_size + 5, self.current_cell_size + 5), 6)
                if (pos_board & self.player_cell) and (self.logic.current_turn == "x"):
                    pg.draw.rect(self.screen, COLOR_PLAYER_CELL_X, (self.middle_width_window + pos_x, pos_y, self.current_cell_size + 5, self.current_cell_size + 5), 6)

    def txt(self):
        if self.winner == "draw":
            msg = "Ничья( (R - заново)"
        elif self.winner != "n":
            msg = f"Победил: {self.winner.upper()} (R - заново)"
        elif self.game_mode.startswith("PvE") and self.logic.current_turn == self.ai.ai_symbol:
            msg = f"Думает бот... | {self.get_current_rule()['name']}"
        else:
            msg = f"Ходит: {self.logic.current_turn.upper()} | {self.get_current_rule()['name']}"

        text_surf = self.font.render(msg, True, TXT_COLOR)
        text_rect = text_surf.get_rect(center=(self.screen.get_width() // 2, self.min_size_window + 50))
        self.screen.blit(text_surf, text_rect)

    def draw(self): # визуализация игры (окно)
        self.screen.fill(BG_COLOR) # очищает все что было в окне, и заливает всё цветом "BG_COLOR" (происходит в скрытом холсте (двойная буферизация)
        if self.state == "MENU":
            self.draw_menu()
        elif self.state == "GAME":
            self.draw_grid() # отрисовывает сетку
            self.draw_object() # отрисовывает x и 0
            self.draw_player_cell() # отрисовка обводки ячейки
            self.txt()
        pg.display.flip() # выводит изображение из скрытого холста в видимый


# запуск игры
if __name__ == "__main__": # проверяет что файл (игра) запущена непосредственно пользователем
    game = Game() # создание объекта для класса Game()
    game.run() # включается бесконечный цикл