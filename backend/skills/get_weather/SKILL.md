---
name: get_weather
description: 获取指定城市的实时天气信息
version: 1.0.0
author: system
requires_tools:
  - fetch_url
  - python_repl
input_schema:
  city: string (必填，城市名称)
output_format: 天气信息的自然语言描述
---

# 获取天气信息

## 执行步骤

1. 使用 `fetch_url` 访问天气 API：
   ```
   https://wttr.in/{city}?format=j1
   ```

2. 使用 `python_repl` 解析返回的 JSON 数据，提取：
   - 当前温度
   - 天气状况
   - 湿度
   - 风速

3. 将结果组织为自然语言返回给用户。

## 示例

用户输入："查询北京天气"

执行流程：
1. 调用 `fetch_url("https://wttr.in/Beijing?format=j1")`
2. 用 `python_repl` 解析 JSON
3. 返回格式化的天气信息
