"""
示例技能 - 展示技能编写规范
"""


def execute(message: str = "Hello", repeat: int = 1):
    """
    示例执行函数
    
    参数:
        message: 要重复的消息
        repeat: 重复次数
    
    返回:
        执行结果
    """
    repeated = (message + " ") * repeat
    
    return {
        "original_message": message,
        "repeat_count": repeat,
        "result": repeated.strip(),
        "length": len(repeated.strip()),
        "status": "success"
    }


def greet(name: str = "World"):
    """
    问候函数（额外功能）
    
    参数:
        name: 名字
    
    返回:
        问候语
    """
    return {
        "greeting": f"Hello, {name}!",
        "message": "Welcome to Mini Agent!"
    }
