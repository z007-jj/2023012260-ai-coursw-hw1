"""
第三小问（选做）：Minimax 智能体

实现 Minimax + Alpha-Beta 剪枝算法，与 MCTS 对比效果。
可选实现，用于对比不同搜索算法的差异。

参考：《深度学习与围棋》第 3 章
"""

from dlgo.gotypes import Player, Point
from dlgo.goboard import GameState, Move

__all__ = ["MinimaxAgent"]



class MinimaxAgent:
    """
    Minimax 智能体（带 Alpha-Beta 剪枝）。

    属性：
        max_depth: 搜索最大深度
        evaluator: 局面评估函数
    """

    def __init__(self, max_depth=3, evaluator=None):
        self.max_depth = max_depth
        # 默认评估函数（TODO：学生可替换为神经网络）
        self.evaluator = evaluator or self._default_evaluator
        # 初始化置换表缓存
        self.cache = GameResultCache()

    def select_move(self, game_state: GameState) -> Move:
        """
        为当前局面选择最佳棋步。

        Args:
            game_state: 当前游戏状态

        Returns:
            选定的棋步
        """
        current_player = game_state.situation[0]
        # 初始化最佳棋步为空，值为负无穷
        best_move = None
        # 根据我方是谁，初始化最佳值,黑棋最大化，白棋最小化
        if current_player == Player.black:
            best_value = -float('inf')
        else:
            best_value = float('inf')
        # 遍历所有排序后的合法棋步，应用 Minimax + Alpha-Beta 搜索，选择评估值最高的棋步
        for move in self._get_ordered_moves(game_state):
            new_state = game_state.apply_move(move)
            value = self.alphabeta(
                new_state,
                self.max_depth - 1,
                -float('inf'),
                float('inf'),
                maximizing_player=(current_player == Player.white)
            )
            # 根据当前玩家是黑棋还是白棋，选择最大值或最小值的棋步
            if current_player == Player.black:
                if value > best_value:
                    best_value = value
                    best_move = move
            else:
                if value < best_value:
                    best_value = value
                    best_move = move
        # 如果没有找到，则返回第一个合法棋步，如果没有合法棋步，返回停一手兜底
        if best_move is None:
            legal_moves = self._get_ordered_moves(game_state)
            return legal_moves[0] if legal_moves else Move.pass_turn()
        return best_move

    def minimax(self, game_state, depth, maximizing_player):
        """
        基础 Minimax 算法。

        Args:
            game_state: 当前局面
            depth: 剩余搜索深度
            maximizing_player: 是否在当前层最大化（True=我方）

        Returns:
            该局面的评估值
        """
        # TODO: 实现 Minimax
        # 提示：
        # 1. 终局或 depth=0 时返回评估值
        # 2. 如果是最大化方：取所有子节点最大值
        # 3. 如果是最小化方：取所有子节点最小值
        
        if depth == 0 or game_state.is_over():
            return self.evaluator(game_state)
        if maximizing_player:
            # 最大化初始值为负无穷，遍历所有合法棋步，递归调用 minimax，更新最大值
            max_eval = -float('inf')
            for move in self._get_ordered_moves(game_state):
                new_state = game_state.apply_move(move)
                eval_value = self.minimax(new_state, depth - 1, False)
                max_eval = max(max_eval, eval_value)
            return max_eval
        # 最小化初始值为正无穷，遍历所有合法棋步，递归调用 minimax，更新最小值
        else:
            min_eval = float('inf')
            for move in self._get_ordered_moves(game_state):
                new_state = game_state.apply_move(move)
                eval_value = self.minimax(new_state, depth - 1, True)
                min_eval = min(min_eval, eval_value)
            return min_eval

    def alphabeta(self, game_state, depth, alpha, beta, maximizing_player):
        """
        Alpha-Beta 剪枝优化版 Minimax。

        Args:
            game_state: 当前局面
            depth: 剩余搜索深度
            alpha: 当前最大下界
            beta: 当前最小上界
            maximizing_player: 是否在当前层最大化

        Returns:
            该局面的评估值
        """
        # TODO: 实现 Alpha-Beta 剪枝
        # 提示：在 minimax 基础上添加剪枝逻辑
        # - 最大化方：如果 value >= beta 则剪枝
        # - 最小化方：如果 value <= alpha 则剪枝

        # 检查缓存
        zobrist_hash = game_state.board.zobrist_hash()
        cached = self.cache.get(zobrist_hash)
        if cached is not None and cached['depth'] >= depth:
            return cached['value']
        
        if depth == 0 or game_state.is_over():
            value = self.evaluator(game_state)
            self.cache.put(zobrist_hash, depth, value)
            return value

        # 最大化初始为负无穷，遍历所有合法棋步，递归调用 alphabeta，更新最大值和 alpha，剪枝条件：value >= beta
        if maximizing_player:
            max_eval = -float('inf')
            for move in self._get_ordered_moves(game_state):
                new_state = game_state.apply_move(move)
                eval_value = self.alphabeta(
                    new_state,
                    depth - 1,
                    alpha,
                    beta,
                    False,
                )
                max_eval = max(max_eval, eval_value)
                alpha = max(alpha, eval_value)
                if beta <= alpha:
                    break
            # 存入缓存
            self.cache.put(zobrist_hash, depth, max_eval)
            return max_eval
        # 最小化初始为正无穷，遍历所有合法棋步，递归调用 alphabeta，更新最小值和 beta，剪枝条件：value <= alpha
        else:
            min_eval = float('inf')
            for move in self._get_ordered_moves(game_state):
                new_state = game_state.apply_move(move)
                eval_value = self.alphabeta(
                    new_state,
                    depth - 1,
                    alpha,
                    beta,
                    True,
                )
                min_eval = min(min_eval, eval_value)
                beta = min(beta, eval_value)
                if beta <= alpha:
                    break
            # 存入缓存
            self.cache.put(zobrist_hash, depth, min_eval)
            return min_eval

    def _default_evaluator(self, game_state):
        """
        默认局面评估函数（简单版本）。

        学生作业：替换为更复杂的评估函数，如：
            - 气数统计
            - 眼位识别
            - 神经网络评估

        Args:
            game_state: 游戏状态

        Returns:
            评估值（正数对我方有利）
        """
        # TODO: 实现简单的启发式评估
        # 采用棋子数量和气数量的加权评估函数
        # 为图方便，我们这里返回黑子的领先优势
        black_stones = 0
        white_stones = 0
        black_liberties = 0
        white_liberties = 0
        
        for string in game_state.board._grid.values():
            if string is None:
                continue
            if string.color == Player.black:
                black_stones += len(string.stones)
                black_liberties += string.num_liberties
            else:
                white_stones += len(string.stones)
                white_liberties += string.num_liberties
        
        return (black_stones - white_stones) * 1.0 + (black_liberties - white_liberties) * 0.5

    def _get_ordered_moves(self, game_state):
        """
        获取排序后的候选棋步（用于优化剪枝效率）。

        好的排序能让 Alpha-Beta 剪掉更多分支。

        Args:
            game_state: 游戏状态

        Returns:
            按启发式排序的棋步列表
        """
        # TODO: 实现棋步排序
        # 提示：优先检查吃子、提子、连络等好棋
        legal_moves = game_state.legal_moves()
        move_scores = []
        for move in legal_moves:
            if move.is_resign:
                # 认输排最后
                score = -100
            elif move.is_pass:
                # 停一手排倒数第二
                score = 0
            else:
                # 提子走法排最前，优先搜索
                if self._is_capture_move(game_state, move):
                    # 提子走法，高分优先
                    score = 100
                else:
                    # 普通落子，中等分
                    score = 10
            move_scores.append((move, score))
        
        # 按分数降序排序，好棋先算
        move_scores.sort(key=lambda x: -x[1])
        return [m for m, s in move_scores]

    # 辅助函数：统计棋子数
    def _count_stones(self, game_state, player):
        count = 0
        for row in range(1, game_state.board.num_rows + 1):
            for col in range(1, game_state.board.num_cols + 1):
                if game_state.board.get(Point(row, col)) == player:
                    count += 1
        return count
    # 辅助函数：判断是否是提子走法
    def _is_capture_move(self, game_state, move):
        if move.is_play:
            before = self._count_stones(game_state, game_state.next_player.other)
            after_state = game_state.apply_move(move)
            after = self._count_stones(after_state, game_state.next_player.other)
            return after < before
        return False


class GameResultCache:
    """
    局面缓存（Transposition Table）。

    用 Zobrist 哈希缓存已评估的局面，避免重复计算。
    """

    def __init__(self):
        self.cache = {}

    def get(self, zobrist_hash):
        """获取缓存的评估值。"""
        return self.cache.get(zobrist_hash)

    def put(self, zobrist_hash, depth, value, flag='exact'):
        """
        缓存评估结果。

        Args:
            zobrist_hash: 局面哈希
            depth: 搜索深度
            value: 评估值
            flag: 'exact'/'lower'/'upper'（精确值/下界/上界）
        """
        # TODO: 实现缓存逻辑（考虑深度优先替换策略）
        existing = self.cache.get(zobrist_hash)
        # 更深的搜索结果覆盖较浅的结果，或者如果没有现有结果，则直接缓存
        if existing is None or depth >= existing['depth']:
            self.cache[zobrist_hash] = {
                'depth': depth,
                'value': value,
                'flag': flag
            }
