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

from code.settings import WIDTH, HEIGHT, FPS, TITLE, BG_COLOR, LINE_COLOR, TXT_COLOR, GRID_MODES, LINE_DOWN_COLOR, current_mode_option, game_mode_option, FONT, SIZE_FONT, COLOR_X, COLOR_0, COLOR_PLAYER_CELL_X, COLOR_PLAYER_CELL_0
from code.game_logic import GameLogic



class Game:
    def __init__(self): # при запуске
        pg.init() # инициализация pg
        self.screen = pg.display.set_mode((WIDTH, HEIGHT), pg.RESIZABLE) # отрисовка окна
        pg.display.set_caption(TITLE) # вывод названия окна
        self.clock = pg.time.Clock() # отслеживание времени и FPS
        self.running = True # переключатель состояния игры
        self.font = pg.font.Font(FONT, SIZE_FONT)

        self.state = "MENU"

        # Режим игры (поле)
        self.current_mode = current_mode_option # размер поля
        self.game_mode = game_mode_option # Режим игры (PvP или PvE)
        self.apply_grid_settings()

        # Кнопки лаунчера
        self.btn_grid_rect = pg.Rect(0, 0, 300, 50)
        self.btn_mode_rect = pg.Rect(0, 0, 300, 50)
        self.btn_start_rect = pg.Rect(0, 0, 300, 60)

        # Логика
        self.logic = GameLogic()


        self.player_cell = 1

        self.winner = "n"

    def apply_grid_settings(self):
        self.cell_size = GRID_MODES[self.current_mode]["cell_size"]
        self.line_count = GRID_MODES[self.current_mode]["line_count"]

    def run(self): # запускает бесконечный игровой цикл
        while self.running: # сам цикл
            self.handle_events() # проверка различных событий (того что нажал игрок)
            self.draw() # очищает окно каждый кадр
            self.clock.tick(FPS) # устанавливает лимит FPS

        pg.quit() # если переключатель выключается - выключает процессы pg
        sys.exit() # закрывает сам процесс программы


    def handle_events(self): # проверка событий (нажатий клавиш)
        for event in pg.event.get(): # собирает список из всего что сделал игрок
            if event.type == pg.QUIT: # если закрывается окно, выключает игру
                self.running = False

            if self.state == "MENU":
                self.handle_events_menu(event)
            elif self.state == "GAME":
                self.handle_events_game(event)

    def handle_events_menu(self, event):  # проверка событий (нажатий клавиш) в меню
        if event.type == pg.MOUSEBUTTONDOWN and event.button == 1:  # ЛКМ
            mouse_pos = event.pos

            if self.btn_grid_rect.collidepoint(mouse_pos):
                modes = list(GRID_MODES.keys())
                next_index = (modes.index(self.current_mode) + 1) % len(modes)
                self.current_mode = modes[next_index]
                self.apply_grid_settings()

#            elif self.btn_mode_rect.collidepoint(mouse_pos):
#                self.game_mode = "PvE" if self.game_mode == "PvP" else "PvP"

            elif self.btn_start_rect.collidepoint(mouse_pos):
                self.logic.reset(self.current_mode)
                self.winner = "n"
                self.player_cell = 1
                self.state = "GAME"


    def handle_events_game(self, event):  # проверка событий (нажатий клавиш) в игре
        if event.type != pg.KEYDOWN:
            return
        if event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE:
            self.state = "MENU"
            return

        if event.key == pg.K_r:
            self.logic.reset(self.current_mode)
            self.winner = "n"
            self.player_cell = 1
            return

        if self.winner != "n":
            return

        n = self.current_mode
        pos = self.player_cell.bit_length() - 1
        row, col = divmod(pos, n)

        if self.logic.current_turn == "0":
            if event.key == pg.K_SPACE:
                self.winner = self.logic.set_bitboard(pos)
                return
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_w:
                    row = (row - 1) % n
                elif event.key == pg.K_a:
                    col = (col - 1) % n
                elif event.key == pg.K_s:
                    row = (row + 1) % n
                elif event.key == pg.K_d:
                    col = (col + 1) % n

        elif self.logic.current_turn == "x":
            if event.key in (pg.K_RSHIFT, pg.K_KP0):
                self.winner = self.logic.set_bitboard(pos)
                return
            if event.type == pg.KEYDOWN:
                if event.key in (pg.K_i, pg.K_KP8, pg.K_UP):
                    row = (row - 1) % n
                elif event.key in (pg.K_j, pg.K_KP4, pg.K_LEFT):
                    col = (col - 1) % n
                elif event.key in (pg.K_k, pg.K_KP5, pg.K_DOWN):
                    row = (row + 1) % n
                elif event.key in (pg.K_l, pg.K_KP6, pg.K_RIGHT):
                    col = (col + 1) % n

        self.player_cell = 1 << (row * n + col)


    def make_bot_move(self): # свзязь между файлом ИИ и кодом
        pass

    def draw_menu(self): # рисует меню
        current_w, current_h = self.screen.get_size()  # реальные размеры окна
        center_x = current_w // 2

        self.btn_grid_rect.center = (center_x, current_h // 2 - 80)
        self.btn_mode_rect.center = (center_x, current_h // 2)
        self.btn_start_rect.center = (center_x, current_h // 2)# + 100)

        title_surf = self.font.render("НАСТРОЙКИ ИГРЫ", True, TXT_COLOR)
        self.screen.blit(title_surf, title_surf.get_rect(center=(center_x, current_h // 2 - 170)))

        def draw_button(rect, text, color, color_txt):
            pg.draw.rect(self.screen, color, rect, border_radius=10)
            pg.draw.rect(self.screen, LINE_COLOR, rect, width=3, border_radius=10)
            txt_surf = self.font.render(text, True, color_txt)
            self.screen.blit(txt_surf, txt_surf.get_rect(center=rect.center))

        draw_button(self.btn_grid_rect, f"Поле: {self.current_mode}x{self.current_mode}", BG_COLOR, TXT_COLOR)
        #draw_button(self.btn_mode_rect, f"Режим: {self.game_mode}", BG_COLOR, TXT_COLOR)
        draw_button(self.btn_start_rect, "ИГРАТЬ", LINE_DOWN_COLOR, TXT_COLOR)

    def draw_grid(self): # рисует игровую сетку в зависимости от режима
        current_w, current_h = self.screen.get_size() # реальные размеры окна
        self.min_size_window = min(current_w, (current_h - 100)) # вычисляет меньшую сторону окна, с учетом того что нужно оставить 100 px в высоте для отрисовки интерфейса
        self.middle_width_window = (current_w - self.min_size_window) // 2 # сколько нужно прибавить к координате x для центрирования в окне
        self.current_cell_size = (self.min_size_window - 50) // self.cell_size

        for i in range(1, self.line_count + 1): # отрисовывает линии сетки, исходя из размера поля
            pos = (i * self.current_cell_size) + 25 # координата для отрисовки линий внутри игрового поля от размера поля
            pg.draw.line(self.screen, LINE_COLOR, (self.middle_width_window + pos, 25), (self.middle_width_window + pos, self.min_size_window - 25), 5) # отрисовка горизонтальных линий
            pg.draw.line(self.screen, LINE_COLOR, (self.middle_width_window + 25, pos), (self.middle_width_window + self.min_size_window - 25, pos), 5) # отрисовка вертикальных линиий

        pg.draw.line(self.screen, LINE_DOWN_COLOR, (self.middle_width_window + 10, self.min_size_window), (self.middle_width_window + self.min_size_window - 10, self.min_size_window), 5) # отрисовка нижней линии для разделения интерфеса и поля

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
        else:
            msg = f"Ходит: {self.logic.current_turn.upper()}"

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