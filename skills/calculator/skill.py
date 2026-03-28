"""
计算器技能 - 数学计算
"""

import math


def execute(expression: str = "", operation: str = "", a: float = 0, b: float = 0):
    """
    执行计算
    
    参数:
        expression: 数学表达式（如 "2 + 2 * 3"）
        operation: 操作类型（add, subtract, multiply, divide, power, sqrt, sin, cos, log）
        a: 第一个操作数
        b: 第二个操作数
    
    返回:
        计算结果
    """
    
    try:
        # 如果提供了表达式，优先使用表达式
        if expression:
            return evaluate_expression(expression)
        
        # 否则使用操作类型
        if not operation:
            return {"error": "请提供expression或operation参数"}
        
        result = None
        
        if operation == "add":
            result = a + b
        elif operation == "subtract":
            result = a - b
        elif operation == "multiply":
            result = a * b
        elif operation == "divide":
            if b == 0:
                return {"error": "除数不能为零"}
            result = a / b
        elif operation == "power":
            result = math.pow(a, b)
        elif operation == "sqrt":
            if a < 0:
                return {"error": "不能对负数开平方"}
            result = math.sqrt(a)
        elif operation == "sin":
            result = math.sin(math.radians(a))
        elif operation == "cos":
            result = math.cos(math.radians(a))
        elif operation == "tan":
            result = math.tan(math.radians(a))
        elif operation == "log":
            if a <= 0:
                return {"error": "对数必须为正数"}
            result = math.log10(a)
        elif operation == "ln":
            if a <= 0:
                return {"error": "对数必须为正数"}
            result = math.log(a)
        elif operation == "factorial":
            if a < 0 or not float(a).is_integer():
                return {"error": "阶乘只能用于非负整数"}
            result = math.factorial(int(a))
        else:
            return {"error": f"未知操作: {operation}"}
        
        return {
            "operation": operation,
            "a": a,
            "b": b if b != 0 or operation in ["add", "subtract", "multiply", "divide", "power"] else None,
            "result": result,
            "status": "success"
        }
        
    except Exception as e:
        return {"error": f"计算错误: {str(e)}"}


def evaluate_expression(expression: str):
    """
    计算数学表达式
    
    参数:
        expression: 数学表达式字符串
    
    返回:
        计算结果
    """
    try:
        # 清理表达式
        expression = expression.strip()
        
        # 替换常用符号
        expr = expression
        expr = expr.replace('^', '**')
        expr = expr.replace('π', 'math.pi')
        expr = expr.replace('pi', 'math.pi')
        
        # 创建安全的计算环境
        safe_dict = {
            'math': math,
            'sin': lambda x: math.sin(math.radians(x)),
            'cos': lambda x: math.cos(math.radians(x)),
            'tan': lambda x: math.tan(math.radians(x)),
            'log': math.log10,
            'ln': math.log,
            'sqrt': math.sqrt,
            'abs': abs,
            'pow': pow,
            'pi': math.pi,
            'e': math.e
        }
        
        result = eval(expr, {"__builtins__": {}}, safe_dict)
        
        return {
            "expression": expression,
            "result": result,
            "status": "success"
        }
        
    except Exception as e:
        return {"error": f"表达式计算错误: {str(e)}"}
