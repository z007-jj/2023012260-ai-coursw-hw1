"""
MCTS (蒙特卡洛树搜索) 智能体模板。

学生作业：完成 MCTS 算法的核心实现。
参考：《深度学习与围棋》第 4 章
"""

from dlgo.gotypes import Player, Point
from dlgo.goboard import GameState, Move
import random
import math

__all__ = ["MCTSAgent"]



class MCTSNode:
    """
    MCTS 树节点。


    属性：
        game_state: 当前局面
        parent: 父节点（None 表示根节点）
        children: 子节点列表
        visit_count: 访问次数
        value_sum: 累积价值（胜场数）
        prior: 先验概率（来自策略网络，可选）
    """

    def __init__(self, game_state, parent=None, prior=1.0):
        self.game_state = game_state
        self.parent = parent
        self.children = []
        self.visit_count = 0
        self.value_sum = 0
        self.prior = prior
        # TODO: 初始化其他必要属性

    @property
    def value(self):
        """计算平均价值 = value_sum / visit_count，防止除零。"""
        # TODO: 实现价值计算
        if self.visit_count == 0:
            return 0
        return self.value_sum / self.visit_count

    def is_leaf(self):
        """是否为叶节点（未展开）。"""
        return len(self.children) == 0

    def is_terminal(self):
        """是否为终局节点。"""
        return self.game_state.is_over()

    def best_child(self, c=1.414):
        """
        选择最佳子节点（UCT 算法）。

        UCT = value + c * sqrt(ln(parent_visits) / visits)

        Args:
            c: 探索常数（默认 sqrt(2)）

        Returns:
            最佳子节点
        """
        # TODO: 实现 UCT 选择
        best_score = -float('inf')
        best_child = None
        for child in self.children:
            if child.visit_count == 0:
                return child  # 未访问的优先
            score = child.value + c * math.sqrt(math.log(self.visit_count) / child.visit_count)
            if score > best_score:
                best_score = score
                best_child = child
        return best_child

    def expand(self):
        """
        展开节点：为一个未尝试的合法棋步创建子节点。

        Returns:
            新创建的子节点（用于后续模拟）
        """
        # TODO: 实现节点展开
        # 获取所有合法棋步
        legal_moves = self.game_state.legal_moves()
        # 过滤掉认输走法，避免在模拟中直接选择认输
        legal_moves = [m for m in legal_moves if not m.is_resign]
        # 对所有合法棋步创建子节点并添加到 children 列表
        for move in legal_moves:
            new_state = self.game_state.apply_move(move)
            child = MCTSNode(new_state, parent=self)
            self.children.append(child)
        # 返回第一个子节点用于模拟
        return self.children[0] if self.children else None

    def backup(self, value):
        """
        反向传播：更新从当前节点到根节点的统计。

        Args:
            value: 从当前局面模拟得到的结果（1=胜，0=负，0.5=和）
        """
        # TODO: 实现反向传播
        # 从当前节点开始，沿父节点路径更新 visit_count 和 value_sum
        node = self
        while node is not None:
            node.visit_count += 1
            node.value_sum += value
            node = node.parent
            value = 1 - value  # 父节点切换视角，翻转结果


class MCTSAgent:
    """
    MCTS 智能体。

    属性：
        num_rounds: 每次决策的模拟轮数
        temperature: 温度参数（控制探索程度）
    """

    def __init__(self, num_rounds=1000, temperature=1.0):
        self.num_rounds = num_rounds
        self.temperature = temperature

    def select_move(self, game_state: GameState) -> Move:
        """
        为当前局面选择最佳棋步。

        流程：
            1. 创建根节点
            2. 进行 num_rounds 轮模拟：
               a. Selection: 用 UCT 选择路径到叶节点
               b. Expansion: 展开叶节点
               c. Simulation: 随机模拟至终局
               d. Backup: 反向传播结果
            3. 选择访问次数最多的棋步

        Args:
            game_state: 当前游戏状态

        Returns:
            选定的棋步
        """
        # TODO: 实现 MCTS 主循环
        # 初始化MCTS树根节点
        root = MCTSNode(game_state)
        # 执行指定轮次的MCTS模拟
        for _ in range(self.num_rounds):
            # 从根节点出发，选择最优路径到某一叶节点
            node = root
            while not node.is_leaf() and not node.is_terminal():
                node = node.best_child()
            # 如果叶节点不是终局，展开该节点
            if not node.is_terminal():
                node = node.expand()
            # 从该节点进行快速模拟，得到结果
            if node:
                value = self._simulate(node.game_state)
            else:
                value = self._simulate(root.game_state)  # 如果没有扩展，直接模拟根节点
            # 反向传播模拟结果，更新树的统计信息
            node.backup(value)
        # 选择最佳移动
        return self._select_best_move(root)

    def _simulate(self, game_state):
        """
        快速模拟（Rollout）：随机走子至终局。

        【第二小问要求】
        标准 MCTS 使用完全随机走子，但需要实现至少两种优化方法：
        1. 启发式走子策略（如：优先选有气、不自杀、提子的走法）
        2. 限制模拟深度（如：最多走 20-30 步后停止评估）
        3. 其他：快速走子评估（RAVE）、池势启发等

        Args:
            game_state: 起始局面

        Returns:
            从当前玩家视角的结果（1=胜, 0=负, 0.5=和）
        """
        # TODO: 实现快速模拟（含两种优化策略）
        # 第一种优化方法，限制最大模拟深度为30步
        max_depth = 30
        depth = 0
        current_state = game_state
        while not current_state.is_over() and depth < max_depth:
            legal_moves = current_state.legal_moves()
            if not legal_moves:
                break
            # 第二种优化方法，启发式走子策略：优先选择提子走法，其次是普通落子，最后是停一手和认输
            weights = []
            for move in legal_moves:
                if move.is_resign:
                    # 模拟时几乎不会选择认输，权重最低
                    weights.append(0.01)
                elif move.is_pass:
                    # 停一手权重极低，避免无意义的连续pass
                    weights.append(0.1)
                else:
                    # 自定义函数用于判断是否是提子走法，提子走法权重最高
                    if self._is_capture_move(current_state, move):
                        weights.append(10.0)
                    else:
                        # 普通落子正常权重
                        weights.append(1.0)
            # 根据权重随机选择走法
            move = random.choices(legal_moves, weights=weights, k=1)[0]
            current_state = current_state.apply_move(move)
            depth += 1
        # 评估终局
        # 如果已到终局，根据赢家返回结果
        if current_state.is_over():
            winner = current_state.winner()
            if winner == game_state.next_player:
                return 1
            elif winner == game_state.next_player.other:
                return 0
            else:
                return 0.5
        else:
            # 如果达到最大模拟深度，尚未达到终局，自定义简单评估函数来进行评价
            return self._evaluate_state(current_state, game_state.next_player)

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
        # 记录当前和下一步后对方棋子数量，如果减少则说明是提子走法
        before = self._count_stones(game_state, game_state.next_player.other)
        after_state = game_state.apply_move(move)
        after = self._count_stones(after_state, game_state.next_player.other)
        return after < before

    def _evaluate_state(self, game_state, player):
        # 记录我方和对方的棋子数，简单地以棋子数之差来评估局面，归一化到0-1范围
        my_stones = self._count_stones(game_state, player)
        opp_stones = self._count_stones(game_state, player.other)
        return 1.0 / (1 + math.exp(opp_stones - my_stones))  # 用logistic函数归一化到0-1

    def _select_best_move(self, root):
        """
        根据访问次数选择最佳棋步。

        Args:
            root: MCTS 树根节点

        Returns:
            最佳棋步
        """
        # TODO: 根据访问次数或价值选择
        # 初始化最佳步骤为空，访问次数为-1
        best_move = None
        best_visits = -1
        # 遍历根节点的子节点，选择访问次数最多的子节点对应的棋步
        for child in root.children:
            if child.visit_count > best_visits:
                best_visits = child.visit_count
                best_move = child.game_state.last_move
        return best_move
