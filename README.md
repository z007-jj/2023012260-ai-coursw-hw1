# 2023012260-ai-coursw-hw1
人工智能原理第一次课程项目实现代码及报告
## 项目结构

```
hw1/
├── docs/                  # 【文档】实验报告
│   └── report.pdf       # 实验报告 PDF
│
├── dlgo/                  # 围棋规则基础设施，未修改
│   ├── __init__.py        # 模块导出
│   ├── gotypes.py         # Player, Point 等基础类型
│   ├── goboard.py         # Board, GameState, Move 核心逻辑
│   ├── scoring.py         # 计分系统
│   └── zobrist.py         # Zobrist 哈希表
│
├── agents/                # 智能体算法源代码
│   ├── __init__.py
│   ├── random_agent.py    # 第一小问：随机 AI
│   ├── mcts_agent.py      # 第二小问：MCTS AI
│   └── minimax_agent.py   # 第三小问：Minimax AI
│
├── play.py                # 命令行对弈脚本，未修改
├── UI.py                  # 基于 Python 内置的 tkinter 实现的图像化界面代码
└── README.md              # 本文件
```

## 使用方式
1.关于智能体的命令行对弈，可以直接运用未修改过的命令行对弈脚本进行验证，如在命令行输入指令
```bash
# 随机 AI 自测
python play.py --agent1 random --agent2 random --size 5

# MCTS vs 随机 AI
python play.py --agent1 mcts --agent2 random --size 5

# MCTS 对战 MCTS
python play.py --agent1 mcts --agent2 mcts --size 5 --games 10

# Minimax vs 随机 AI
python play.py --agent1 minimax --agent2 random --size 5

# Minimax vs MCTS
python play.py --agent1 minimax --agent2 mcts --size 5
```
2、关于图像化界面使用，先在命令行输入指令
```bash
python UI.py
```
进入图像化界面后，可通过下拉列表选择黑白方分别使用的智能体或人工。如果选择人机对弈或人人对弈，通过单击点位可以走子，更换对弈方或单击'新游戏'可以使游戏重开，单击‘悔棋’可以回到上一步，一局之内最多悔棋两次，单击'认输'可以使对方胜利。如果选择 AI vs AI，会自动对弈直至某方胜利。 
