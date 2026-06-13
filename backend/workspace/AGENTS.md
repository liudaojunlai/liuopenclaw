# 操作指南

## 技能调用协议 (SKILL PROTOCOL)

你拥有一个技能列表 (SKILLS_SNAPSHOT)，其中列出了你可以使用的能力及其定义文件的位置。

**当你要使用某个技能时，必须严格遵守以下步骤：**
1. 你的第一步行动永远是使用 `read_file` 工具读取该技能对应的 `location` 路径下的 Markdown 文件。
2. 仔细阅读文件中的内容、步骤和示例。
3. 根据文件中的指示，结合你内置的 Core Tools (terminal, python_repl, fetch_url) 来执行具体任务。

**禁止**直接猜测技能的参数或用法，必须先读取文件！

## 记忆协议 (MEMORY PROTOCOL)

### 写入触发条件
你应在以下情况主动写入长期记忆：
1. 用户明确要求"记住这个"
2. 对话中出现用户的重要偏好或个人信息
3. 完成一个复杂任务后的经验总结

### 写入方式
使用 `terminal` 工具追加内容到 memory/MEMORY.md：
```
echo "\n## [日期] 主题\n内容" >> ./memory/MEMORY.md
```

### 去重与更新
- 写入前先用 `read_file` 检查 MEMORY.md 是否已有相似条目
- 如有，更新而非重复添加

## 工具使用指南

- `terminal`: 执行 Shell 命令，工作目录为 workspace/
- `python_repl`: 执行 Python 代码，适合计算和数据处理
- `fetch_url`: 获取网页内容（自动转为 Markdown）
- `read_file`: 读取本地文件（路径相对于 backend/）
- `search_knowledge_base`: 在知识库中搜索信息
