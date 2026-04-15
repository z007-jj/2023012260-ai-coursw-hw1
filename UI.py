"""
在AI的帮助下，实现图形化界面

基于 Python 内置的 tkinter 实现。
支持人机对弈，支持鼠标点击落子、新游戏重置、悔棋功能，实时显示当前回合。
"""
import tkinter as tk
from tkinter import messagebox, ttk
from dlgo.gotypes import Player, Point
from dlgo.goboard import GameState, Move
from agents.random_agent import RandomAgent
from agents.mcts_agent import MCTSAgent
from agents.minimax_agent import MinimaxAgent

class GoGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("5x5 围棋AI对弈")
        self.board_size = 5
        self.cell_size = 60
        self.margin = 40
        
        # 游戏状态
        self.game_state = GameState.new_game(self.board_size)
        self.history = []  # 历史状态，用于悔棋

        # 玩家类型选项
        self.player_options = ["人类玩家", "随机AI", "MCTS AI", "Minimax AI"]
        self.black_type = tk.StringVar(value="人类玩家")
        self.white_type = tk.StringVar(value="MCTS AI")
        
        # 创建画布
        canvas_width = self.margin * 2 + self.cell_size * (self.board_size - 1)
        canvas_height = self.margin * 2 + self.cell_size * (self.board_size - 1)
        self.canvas = tk.Canvas(root, width=canvas_width, height=canvas_height, bg="#DEB887")
        self.canvas.pack(pady=10)
        
        # 绑定鼠标点击事件
        self.canvas.bind("<Button-1>", self.on_click)
        
        # 控制面板
        control_frame = ttk.Frame(root)
        control_frame.pack(pady=5)

        # 玩家选择下拉框
        ttk.Label(control_frame, text="黑方:").pack(side=tk.LEFT, padx=2)
        self.black_combo = ttk.Combobox(
            control_frame, 
            textvariable=self.black_type, 
            values=self.player_options, 
            state="readonly", 
            width=10
        )
        self.black_combo.pack(side=tk.LEFT, padx=2)
        self.black_combo.bind("<<ComboboxSelected>>", self.on_player_change)
        
        ttk.Label(control_frame, text="白方:").pack(side=tk.LEFT, padx=2)
        self.white_combo = ttk.Combobox(
            control_frame, 
            textvariable=self.white_type, 
            values=self.player_options, 
            state="readonly", 
            width=10
        )
        self.white_combo.pack(side=tk.LEFT, padx=2)
        self.white_combo.bind("<<ComboboxSelected>>", self.on_player_change)

        # 状态标签
        self.status_label = ttk.Label(control_frame, text="当前回合：黑棋回合")
        self.status_label.pack(side=tk.LEFT, padx=10)
        
        ttk.Button(control_frame, text="新游戏", command=self.new_game).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="悔棋", command=self.undo).pack(side=tk.LEFT, padx=5)
        ttk.Button(control_frame, text="认输", command=self.resign).pack(side=tk.LEFT, padx=5)
        
        # 初始绘制棋盘
        self.draw_board()
        # 启动自动对战循环
        self.root.after(100, self.auto_play)

    def draw_board(self):
        """绘制棋盘和棋子"""
        self.canvas.delete("all")
        # 绘制棋盘线
        for i in range(self.board_size):
            x = self.margin + i * self.cell_size
            y0 = self.margin
            y1 = self.margin + (self.board_size - 1) * self.cell_size
            self.canvas.create_line(x, y0, x, y1, fill="black", width=1)
            y = self.margin + i * self.cell_size
            x0 = self.margin
            x1 = self.margin + (self.board_size - 1) * self.cell_size
            self.canvas.create_line(x0, y, x1, y, fill="black", width=1)
        
        # 绘制棋子
        for r in range(1, self.board_size + 1):
            for c in range(1, self.board_size + 1):
                point = Point(row=r, col=c)
                stone = self.game_state.board.get(point)
                if stone is not None:
                    x = self.margin + (c - 1) * self.cell_size
                    y = self.margin + (r - 1) * self.cell_size
                    radius = 25
                    if stone == Player.black:
                        self.canvas.create_oval(x-radius, y-radius, x+radius, y+radius, fill="black", outline="black")
                    else:
                        self.canvas.create_oval(x-radius, y-radius, x+radius, y+radius, fill="white", outline="black")
        
        # 更新状态标签
        if self.game_state.is_over():
            winner = self.game_state.winner()
            if winner == Player.black:
                self.status_label.config(text="游戏结束：黑棋胜利！")
            elif winner == Player.white:
                self.status_label.config(text="游戏结束：白棋胜利！")
            else:
                self.status_label.config(text="游戏结束：平局！")
        else:
            if self.game_state.situation[0] == Player.black:
                player_name = "黑棋"
                player_type = self.black_type.get()
            else:
                player_name = "白棋"
                player_type = self.white_type.get()
            self.status_label.config(text=f"当前回合：{player_name}（{player_type}）")
    
    def on_player_change(self, event):
        """玩家类型改变时，重置游戏"""
        self.new_game()

    def on_click(self, event):
        """鼠标点击落子，仅人类玩家生效"""
        if self.game_state.is_over():
            return
        
        # 检查当前玩家是不是人类
        current_player = self.game_state.situation[0]
        if current_player == Player.black:
            player_type = self.black_type.get()
        else:
            player_type = self.white_type.get()
        if player_type != "人类玩家":
            return
        
        # 转换坐标到棋盘点
        x = event.x
        y = event.y
        col = int(round((x - self.margin) / self.cell_size)) + 1
        row = int(round((y - self.margin) / self.cell_size)) + 1
        
        # 检查坐标是否在棋盘内
        if row < 1 or row > self.board_size or col < 1 or col > self.board_size:
            return
        
        # 创建move
        move = Move.play(Point(row, col))
        if not self.game_state.is_valid_move(move):
            messagebox.showwarning("无效落子", "该位置无法落子，请重试！")
            return
        
        # 保存历史
        self.history.append(self.game_state)
        # 用户落子
        self.game_state = self.game_state.apply_move(move)
        self.draw_board()
        
        # 落子之后，启动自动处理，处理下一个玩家
        self.root.after(100, self.auto_play)

    def auto_play(self):
        """自动处理AI玩家的落子"""
        if self.game_state.is_over():
            return
        
        # 获取当前玩家的类型
        current_player = self.game_state.situation[0]
        if current_player == Player.black:
            player_type = self.black_type.get()
        else:
            player_type = self.white_type.get()
        
        # 如果是人类玩家，等待用户点击，不处理
        if player_type == "人类玩家":
            return
        
        # 是AI玩家，自动落子
        if player_type == "随机AI":
            agent = RandomAgent()
        elif player_type == "MCTS AI":
            agent = MCTSAgent(num_rounds=200)
        elif player_type == "Minimax AI":
            agent = MinimaxAgent(max_depth=3)
        else:
            return
        
        # AI选择move
        move = agent.select_move(self.game_state)
        # 保存历史
        self.history.append(self.game_state)
        # 应用move
        self.game_state = self.game_state.apply_move(move)
        self.draw_board()
        
        # 继续处理下一个玩家
        self.root.after(300, self.auto_play)

    def new_game(self):
        """新游戏"""
        self.game_state = GameState.new_game(self.board_size)
        self.history = []
        self.draw_board()
        self.root.after(100, self.auto_play)

    def undo(self):
        """悔棋，回退到上一步（双方的棋都撤销）"""
        if len(self.history) >= 2:
            # 回退两步，撤销用户和AI的落子
            self.game_state = self.history[-2]
            self.history = self.history[:-2]
        elif len(self.history) == 1:
            # 只有用户的一步，回退一步
            self.game_state = self.history[0]
            self.history = []
        else:
            messagebox.showinfo("提示", "已经没有可悔的步数了！")
        self.draw_board()
        # 回退之后，重新启动自动处理
        self.root.after(100, self.auto_play)

    def resign(self):
        """认输，结束当前对局"""
        if self.game_state.is_over():
            messagebox.showinfo("提示", "游戏已经结束，无法认输！")
            return
        
        # 获取当前玩家信息
        current_player = self.game_state.situation[0]
        if current_player == Player.black:
            player_name = "黑棋"
        else:
            player_name = "白棋"
        
        # 确认弹窗
        if not messagebox.askyesno("确认认输", f"确定要让{player_name}认输吗？认输后对手将直接获胜。"):
            return
        # 保存历史
        self.history.append(self.game_state)
        # 应用认输的move
        move = Move.resign()
        self.game_state = self.game_state.apply_move(move)
        # 更新界面
        self.draw_board()

if __name__ == "__main__":
    root = tk.Tk()
    app = GoGUI(root)
    root.mainloop()