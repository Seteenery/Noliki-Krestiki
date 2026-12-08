# Размеры игрового окна
WIDTH = 500 # ширина окна в px
HEIGHT = round(WIDTH + 100 ) # высота окна в px

FPS = 60 # лимит FPS игры

# Цвета интерфейса и поля
BG_COLOR = (30, 30, 30) # фон окна
LINE_COLOR = (120, 120, 120) # линии сетки
LINE_DOWN_COLOR = (120, 120, 0) # нижняя линия для разделения поля и интерфейса
TXT_COLOR = (206, 213, 219)
COLOR_X = (120, 56, 0)
COLOR_0 = (58, 120, 0)
COLOR_PLAYER_CELL_X = (161, 75, 0)
COLOR_PLAYER_CELL_0 = (70, 145, 0)

TITLE = "Нолики-Крестики" # название окна

# Интерфейс
FONT = None
SIZE_FONT = 20

# Настройки игровой сетки
current_mode_option = 3
GRID_MODES = {
    3: {"cell_size": 3, "line_count": 2},  # поле 3х3: 2 линии
    4: {"cell_size": 4, "line_count": 3},  # поле 4х4: 3 линии
    5: {"cell_size": 5, "line_count": 4}   # поле 5х5: 4 линии
}

# Режим игры
game_mode_option = "PvP" # "PvP" или "PvE"