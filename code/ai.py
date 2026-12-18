import random

class TicTacToeAI:
    def __init__(self, ai_symbol="x", difficulty="normal"):
        self.ai_symbol = ai_symbol
        self.human_symbol = "0" if ai_symbol == "x" else "x"
        self.difficulty = difficulty  # "normal" (обычная) или "easy" (уменьшенная)

    def get_best_move(self, logic):
        """Возвращает индекс лучшей клетки (0 .. n*n - 1) для текущего состояния logic."""
        n = logic.board_size
        total_cells = n * n
        full_board = (1 << total_cells) - 1
        occupied = logic.bitboard_0 | logic.bitboard_x

        free_cells = [i for i in range(total_cells) if not (occupied & (1 << i))]
        if not free_cells:
            return None

        # В уменьшенной сложности бот с вероятностью 45% делает случайный ход
        if self.difficulty == "easy" and random.random() < 0.45:
            return random.choice(free_cells)

        # Первый ход на пустом поле
        if occupied == 0:
            if self.difficulty == "easy":
                return random.choice(free_cells)
            center = (n // 2) * n + (n // 2)
            if logic.igra == "32":  # в поддавках центр на 3x3 проигрышный
                return random.choice([0, 2, 6, 8])
            return center

        # Подбираем глубину поиска в зависимости от сложности и размера поля
        if self.difficulty == "easy":
            max_depth = 1 if n >= 4 else 2
        elif n == 3:
            max_depth = 9
        elif n == 4:
            max_depth = 4 if len(free_cells) > 8 else 6
        else:  # 5x5
            max_depth = 3 if len(free_cells) > 14 else 4

        combinations = logic.win_combinations[logic.igra]
        is_misere = (logic.igra == "32")

        center_coord = (n - 1) / 2.0
        free_cells.sort(
            key=lambda pos: abs((pos // n) - center_coord) + abs((pos % n) - center_coord)
        )

        best_score = float("-inf")
        best_moves = []
        alpha = float("-inf")
        beta = float("inf")

        for pos in free_cells:
            mask = 1 << pos
            if self.ai_symbol == "x":
                b_x = logic.bitboard_x | mask
                b_0 = logic.bitboard_0
            else:
                b_x = logic.bitboard_x
                b_0 = logic.bitboard_0 | mask

            score = self._minimax(
                b_x, b_0, depth=1, max_depth=max_depth,
                is_maximizing=False, alpha=alpha, beta=beta,
                combinations=combinations, full_board=full_board,
                is_misere=is_misere
            )

            if score > best_score:
                best_score = score
                best_moves = [pos]
            elif score == best_score:
                best_moves.append(pos)

            alpha = max(alpha, best_score)

        return random.choice(best_moves)

    def _check_winner(self, b_x, b_0, combinations, is_misere):
        for mask in combinations:
            if (b_x & mask) == mask:
                return "0" if is_misere else "x"
            if (b_0 & mask) == mask:
                return "x" if is_misere else "0"
        return "n"

    def _evaluate_board(self, b_x, b_0, combinations, is_misere):
        """Эвристическая оценка позиции для полей 4x4 и 5x5."""
        ai_board = b_x if self.ai_symbol == "x" else b_0
        hu_board = b_0 if self.ai_symbol == "x" else b_x

        score = 0
        for mask in combinations:
            ai_hits = (ai_board & mask).bit_count()
            hu_hits = (hu_board & mask).bit_count()

            if ai_hits > 0 and hu_hits == 0:
                score += ai_hits ** 3
            elif hu_hits > 0 and ai_hits == 0:
                score -= (hu_hits ** 3) * 1.2

        return -score if is_misere else score

    def _minimax(self, b_x, b_0, depth, max_depth, is_maximizing,
                 alpha, beta, combinations, full_board, is_misere):
        winner = self._check_winner(b_x, b_0, combinations, is_misere)
        if winner == self.ai_symbol:
            return 10000 - depth
        if winner == self.human_symbol:
            return -10000 + depth

        occupied = b_x | b_0
        if occupied == full_board:
            return 0

        if depth >= max_depth:
            return self._evaluate_board(b_x, b_0, combinations, is_misere)

        total_cells = full_board.bit_length()

        if is_maximizing:
            max_eval = float("-inf")
            for pos in range(total_cells):
                mask = 1 << pos
                if not (occupied & mask):
                    next_x = (b_x | mask) if self.ai_symbol == "x" else b_x
                    next_0 = (b_0 | mask) if self.ai_symbol == "0" else b_0
                    val = self._minimax(
                        next_x, next_0, depth + 1, max_depth,
                        False, alpha, beta, combinations, full_board, is_misere
                    )
                    max_eval = max(max_eval, val)
                    alpha = max(alpha, val)
                    if beta <= alpha:
                        break
            return max_eval
        else:
            min_eval = float("inf")
            for pos in range(total_cells):
                mask = 1 << pos
                if not (occupied & mask):
                    next_x = (b_x | mask) if self.human_symbol == "x" else b_x
                    next_0 = (b_0 | mask) if self.human_symbol == "0" else b_0
                    val = self._minimax(
                        next_x, next_0, depth + 1, max_depth,
                        True, alpha, beta, combinations, full_board, is_misere
                    )
                    min_eval = min(min_eval, val)
                    beta = min(beta, val)
                    if beta <= alpha:
                        break
            return min_eval
