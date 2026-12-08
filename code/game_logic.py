class GameLogic:
    def __init__(self, board_size=3):
        self.board_size = board_size
        # Битборды
        self.bitboard_0 = 0
        self.bitboard_x = 0


        self.current_turn = "0" # кто начинает игру

        # Win Комбинации
        self.win_combinations = {
            "31": [
                0b000000111,
                0b000111000,
                0b111000000,

                0b001001001,
                0b010010010,
                0b100100100,

                0b100010001,
                0b001010100
            ],
            "41": [
                0b000000111,
                0b000111000,
                0b111000000,

                0b001001001,
                0b010010010,
                0b100100100,

                0b100010001,
                0b001010100
            ]
        }

    def reset(self, board_size):
        self.board_size = board_size
        self.bitboard_0 = 0
        self.bitboard_x = 0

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

    # Проверка победы
    def win_check(self, igra):
        combinations = self.win_combinations[igra]
        if igra == "31":
            for i in range(len(combinations)):
                mask = combinations[i]
                if (self.bitboard_x & mask) == mask: # победа x
                    return "x"
                if (self.bitboard_0 & mask) == mask: # победа 0
                    return "0"
            return "n" # без побед