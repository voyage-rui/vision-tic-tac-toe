"""三子棋落点示例。仅接收模拟棋盘，无摄像头或硬件依赖。"""

import argparse
from functools import lru_cache

LINES = ((0, 1, 2), (3, 4, 5), (6, 7, 8),
         (0, 3, 6), (1, 4, 7), (2, 5, 8),
         (0, 4, 8), (2, 4, 6))
EXAMPLE = "BB.WW...."  # B 黑子，W 白子，. 空格。按行从左到右排列。


def result(board):
    """从黑方视角计分。尚未结束时返回 None。"""
    for a, b, c in LINES:
        if board[a] == board[b] == board[c] != ".":
            return 1 if board[a] == "B" else -1
    return 0 if "." not in board else None


def choices(board, color):
    """键为 1 至 9 的格号，值为双方都采取最优策略时的结果。"""
    if result(board) is not None:
        return {}
    other = "W" if color == "B" else "B"
    return {
        i + 1: minimax(board[:i] + color + board[i + 1:], other)
        for i, cell in enumerate(board) if cell == "."
    }


@lru_cache(maxsize=None)
def minimax(board, color):
    value = result(board)
    if value is not None:
        return value
    select = max if color == "B" else min
    return select(choices(board, color).values())


def next_player(board):
    if len(board) != 9 or set(board) - set("BW."):
        raise ValueError("棋盘需要 9 个字符，只能使用 B、W 和 .")
    delta = board.count("B") - board.count("W")
    if delta not in (0, 1):
        raise ValueError("黑方先手，黑子数应等于白子数或比白子数多一枚")
    if result(board) is not None:
        raise ValueError("棋盘已出现三子连线或已满，请输入仍可落子的局面")
    return "B" if delta == 0 else "W"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="按黑方视角给每个可选落点评分")
    parser.add_argument("board", nargs="?", default=EXAMPLE, help="按行输入 9 格，B 黑、W 白、. 空")
    board = parser.parse_args().board.upper()
    try:
        turn = next_player(board)
    except ValueError as exc:
        parser.error(str(exc))
    scores = choices(board, turn)
    print("\n".join(" ".join(board[i:i+3]) for i in (0, 3, 6)))
    for cell, value in scores.items():
        print(f"{cell} 号格  {value:+d}")
    name, select = ("黑", max) if turn == "B" else ("白", min)
    print(f"{name}方选择 {select(scores, key=scores.get)} 号格")
    assert result("BBBWW....") == 1
    assert result("BB.WWW..B") == -1
    assert result("BWBWWBBBW") == 0
    assert minimax(".........", "B") == 0
    assert choices("BBBWW....", "W") == {}
    assert choices(EXAMPLE, "B") == {3: 1, 6: 0, 7: -1, 8: -1, 9: -1}
