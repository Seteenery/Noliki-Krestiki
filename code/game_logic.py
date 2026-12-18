class GameLogic:
    def __init__(self, board_size=3):
        self.board_size = board_size
        # Битборды
        self.bitboard_0 = 0
        self.bitboard_x = 0


        self.current_turn = "0" # кто начинает игру
        self.igra = "31"

        # Win Комбинации для всех 9 режимов
        self.win_combinations = self._build_all_combinations()

    def _generate_line_masks(self, n, win_len): # генерация линий маски победы
        masks = []
        # Горизонтали
        for r in range(n):
            for c in range(n - win_len + 1):
                mask = 0
                for k in range(win_len):
                    mask |= 1 << (r * n + (c + k))
                masks.append(mask)
        # Вертикали
        for r in range(n - win_len + 1):
            for c in range(n):
                mask = 0
                for k in range(win_len):
                    mask |= 1 << ((r + k) * n + c)
                masks.append(mask)
        # Главные диагонали (\)
        for r in range(n - win_len + 1):
            for c in range(n - win_len + 1):
                mask = 0
                for k in range(win_len):
                    mask |= 1 << ((r + k) * n + (c + k))
                masks.append(mask)
        # Побочные диагонали (/)
        for r in range(n - win_len + 1):
            for c in range(win_len - 1, n):
                mask = 0
                for k in range(win_len):
                    mask |= 1 << ((r + k) * n + (c - k))
                masks.append(mask)
        return masks

    def _build_all_combinations(self):
        # Квадраты 2x2 для поля 4x4
        squares_4x4 = []
        for r in range(3):
            for c in range(3):
                mask = (
                        (1 << (r * 4 + c))
                        | (1 << (r * 4 + c + 1))
                        | (1 << ((r + 1) * 4 + c))
                        | (1 << ((r + 1) * 4 + c + 1))
                )
                squares_4x4.append(mask)

        # Кресты (+) 3x3 для поля 5x5 (9 возможных центров)
        crosses_5x5 = []
        for r in range(1, 4):
            for c in range(1, 4):
                mask = (
                        (1 << (r * 5 + c))  # центр
                        | (1 << ((r - 1) * 5 + c))  # верх
                        | (1 << ((r + 1) * 5 + c))  # низ
                        | (1 << (r * 5 + (c - 1)))  # лево
                        | (1 << (r * 5 + (c + 1)))  # право
                )
                crosses_5x5.append(mask)

        classic_3 = self._generate_line_masks(3, 3)

        return {
            # 3x3
            "31": classic_3,  # классика
            "32": classic_3,  # поддавки (те же линии, обратный исход)
            "33": [0b101000101, 0b010111010],  # 4 угла или центральный "+"
            # 4x4
            "41": self._generate_line_masks(4, 4),  # классика 4 в ряд
            "42": squares_4x4,  # квадраты 2x2
            "43": self._generate_line_masks(4, 3),  # три в ряд на 4x4
            # 5x5
            "51": self._generate_line_masks(5, 5),  # классика 5 в ряд
            "52": self._generate_line_masks(5, 4),  # четыре в ряд на 5x5
            "53": crosses_5x5  # крест 3x3 на 5x5
        }




    def reset(self, board_size, rule_id=None):
        self.board_size = board_size
        self.current_turn = "0"
        self.bitboard_0 = 0
        self.bitboard_x = 0
        self.igra = rule_id if rule_id else f"{board_size}1"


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
        is_misere = (self.igra == "32")  # Поддавки: собравший линию проигрывает

        for mask in combinations:
            if (self.bitboard_x & mask) == mask:
                return "0" if is_misere else "x"
            if (self.bitboard_0 & mask) == mask:
                return "x" if is_misere else "0"
        return "n"  # без побед