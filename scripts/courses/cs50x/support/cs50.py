"""cs50.py —— 与哈佛 CS50 Python 库兼容的精简实现（海纳协会）。

官方行为（cs50.readthedocs.io / pypi cs50）：
- get_string(prompt)：等价于 input(prompt)，提示打印到标准输出；EOF 返回 None。
- get_int / get_float：先打印提示读一行，内容不合法就用同一个提示重新提问。

学员代码 `from cs50 import get_int` 在判题环境中直接可用。
"""


def get_string(prompt):
    if not isinstance(prompt, str):
        raise TypeError("prompt must be of type str")
    try:
        return input(prompt)
    except EOFError:
        return None


def get_int(prompt):
    while True:
        s = get_string(prompt)
        if s is None:
            return None
        try:
            return int(s, 10)
        except ValueError:
            pass


def get_float(prompt):
    while True:
        s = get_string(prompt)
        if s is None:
            return None
        try:
            return float(s)
        except (ValueError, OverflowError):
            pass
