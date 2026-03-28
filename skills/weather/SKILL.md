---
name: weather
description: 获取天气信息，支持全球城市
version: 1.0.0
author: mini-agent
---

# Weather Skill

使用 wttr.in 免费API获取天气信息，无需API密钥。

## 功能

- 获取当前天气
- 获取天气预报
- 支持全球城市
- 多种输出格式

## 使用方法

### 快速查询

```bash
curl -s "wttr.in/城市名?format=3"
```

示例输出:
```
Beijing: ⛅️ +8°C
```

### 完整天气报告

```bash
curl -s "wttr.in/城市名?T"
```

### 格式化输出

```bash
# 城市: 天气 温度 湿度 风速
curl -s "wttr.in/Beijing?format=%l:+%c+%t+%h+%w"
```

格式代码:
- `%l` - 城市名
- `%c` - 天气状况
- `%t` - 温度
- `%h` - 湿度
- `%w` - 风速
- `%m` - 月相

### 查询选项

- `?m` - 使用公制单位
- `?u` - 使用英制单位
- `?0` - 仅当前天气
- `?1` - 今天+明天
- `?2` - 两天预报

### 示例城市

- Beijing / 北京
- Shanghai / 上海
- Tokyo / 东京
- London / 伦敦
- New York / 纽约

支持中文城市名（需要URL编码）

## 备用API

如果 wttr.in 不可用，可使用 Open-Meteo:

```bash
# 需要经纬度
curl -s "https://api.open-meteo.com/v1/forecast?latitude=39.9&longitude=116.4&current_weather=true"
```

## 注意事项

1. 免费服务，有速率限制
2. 城市名支持中英文
3. 空格需要用+或%20代替
4. 机场代码也可使用（如JFK、PEK）
