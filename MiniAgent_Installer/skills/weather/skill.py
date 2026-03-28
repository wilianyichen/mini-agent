"""
天气技能 - 获取全球城市天气信息
使用 wttr.in API (免费，无需API Key)
"""

import urllib.request
import urllib.parse
import json


def execute(city: str = "Beijing", format_type: str = "simple", days: int = 0):
    """
    获取天气信息
    
    参数:
        city: 城市名（英文或中文）
        format_type: 输出格式
            - simple: 简洁格式 (城市: 天气 温度)
            - full: 完整天气报告
            - json: JSON格式
        days: 预报天数 (0=今天, 1=今天+明天, 2=三天)
    
    返回:
        天气信息
    """
    
    # URL编码城市名
    encoded_city = urllib.parse.quote(city)
    
    try:
        if format_type == "simple":
            # 简洁格式
            url = f"https://wttr.in/{encoded_city}?format=3"
            with urllib.request.urlopen(url, timeout=10) as response:
                result = response.read().decode('utf-8').strip()
                return {
                    "city": city,
                    "weather": result,
                    "format": "simple"
                }
        
        elif format_type == "json":
            # JSON格式
            url = f"https://wttr.in/{encoded_city}?format=j1"
            with urllib.request.urlopen(url, timeout=10) as response:
                data = json.loads(response.read().decode('utf-8'))
                
                # 提取关键信息
                current = data['current_condition'][0]
                return {
                    "city": city,
                    "temperature": current['temp_C'],
                    "feels_like": current['FeelsLikeC'],
                    "weather_desc": current['weatherDesc'][0]['value'],
                    "humidity": current['humidity'],
                    "wind": f"{current['windspeedKmph']} km/h",
                    "observation_time": current['observation_time'],
                    "format": "json"
                }
        
        else:
            # 完整格式（文本）
            url = f"https://wttr.in/{encoded_city}?T"
            with urllib.request.urlopen(url, timeout=10) as response:
                result = response.read().decode('utf-8')
                return {
                    "city": city,
                    "weather": result,
                    "format": "full"
                }
                
    except urllib.error.URLError as e:
        return {
            "error": f"网络请求失败: {str(e)}",
            "suggestion": "请检查网络连接，或尝试其他城市名"
        }
    except Exception as e:
        return {
            "error": f"获取天气失败: {str(e)}"
        }


# 便捷函数
def get_current(city: str = "Beijing"):
    """获取当前天气（简洁版）"""
    return execute(city, format_type="simple")


def get_full(city: str = "Beijing"):
    """获取完整天气报告"""
    return execute(city, format_type="full")


def get_json(city: str = "Beijing"):
    """获取JSON格式天气数据"""
    return execute(city, format_type="json")
