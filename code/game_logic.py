class GameLogic:
    def __init__(self, board_size=3):
        self.board_size = board_size
        # Битборды
        self.bitboard_0 = 0
        self.bitboard_x = 0


        self.current_turn = "0" # кто начинает игру
        self.igra = "31"

        # Win Комбинации
        self.win_combinations = {
            "31": [
                # Горизонтали
                0b000000111,
                0b000111000,
                0b111000000,
                # Вертикали
                0b001001001,
                0b010010010,
                0b100100100,
                # Диагонали
                0b100010001,
                0b001010100
            ],
            "41": [
                # Горизонтали
                0b0000000000001111,
                0b0000000011110000,
                0b0000111100000000,
                0b1111000000000000,
                # Вертикали
                0b0001000100010001,
                0b0010001000100010,
                0b0100010001000100,
                0b1000100010001000,
                # Диагонали
                0b1000010000100001,
                0b0001001001001000
            ],
            "51": [
                # Горизонтали
                0b0000000000000000000011111,
                0b0000000000000001111100000,
                0b0000000000111110000000000,
                0b0000011111000000000000000,
                0b1111100000000000000000000,
                # Вертикали
                0b0000100001000010000100001,
                0b0001000010000100001000010,
                0b0010000100001000010000100,
                0b0100001000010000100001000,
                0b1000010000100001000010000,
                # Диагонали
                0b1000001000001000001000001,
                0b0000100010001000100010000
            ]
        }

    def reset(self, board_size):
        self.board_size = board_size
        self.current_turn = "0"
        self.bitboard_0 = 0
        self.bitboard_x = 0
        self.igra = f"{board_size}1"

    # Проверка занятости
    def cell_check(self, position):
        mask = 1 << position
        return not ((self.bitboard_x | self.bitboard_0) & mask)

    # Установить бит
    def set_bitboard(self, position):
        if self.cell_check(position):
            mask = 1 << position
            if self.current_turn == "0":
                self.bitboard_0 |= mask
                self.current_turn = "x"

            elif self.current_turn == "x":
                self.bitboard_x |= mask
                self.current_turn = "0"

            winner = self.win_check()
            if winner != "n":
                return winner # победитель

            full_board = (1 << (self.board_size ** 2)) - 1
            if (self.bitboard_x | self.bitboard_0) == full_board:
                return "draw" # ничья

        return "n" # без побед и/или занятия клеток

        # Проверка победы
    def win_check(self):
        combinations = self.win_combinations[self.igra]
        for i in range(len(combinations)):
            mask = combinations[i]
            if (self.bitboard_x & mask) == mask: # победа x
                return "x"
            if (self.bitboard_0 & mask) == mask: # победа 0
                return "0"
        return "n" # без побед