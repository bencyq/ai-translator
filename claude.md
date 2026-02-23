# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**AI 翻译助手** - macOS 菜单栏翻译应用，通过 `Ctrl+C+C` 快捷键对选中文本进行 AI 翻译。

支持：
- OpenAI 和 Anthropic API 的流式翻译
- 自动 fallback 机制（模型失败时自动切换）
- 单词智能检测（单词返回详细解释，句子返回简洁翻译）
- 自定义 API base_url 支持（兼容第三方 API 服务）

## Quick Start

```bash
# 1. 安装依赖
pip install -r requirements.txt
pip install -r requirements-dev.txt

# 2. 配置 API Key（首次运行时会自动创建配置文件）
python -m src.config  # 生成默认配置到 ~/.config/ai-translator/config.json

# 3. 编辑配置文件，填入你的 API key
# 配置文件位置：~/.config/ai-translator/config.json
# 至少配置一个可用的模型（设置 api_key 和 enabled: true）

# 4. 测试 API 连接
python tests/test_api.py

# 5. 测试翻译功能
python tests/test_word_translation.py

# 6. 运行单元测试
pytest tests/ -v
```

**环境要求：**
- Python 3.8+
- macOS（用于菜单栏和快捷键功能）

## Directory Structure

```
ai-translator/
├── src/
│   ├── config.py       # 配置管理
│   ├── history.py      # 历史记录
│   └── translator.py   # 翻译核心逻辑
├── tests/
│   ├── test_config.py           # 配置模块单元测试
│   ├── test_history.py          # 历史记录单元测试
│   ├── test_api.py              # API 连接测试（需要 API key）
│   └── test_word_translation.py # 翻译功能测试（需要 API key）
├── requirements.txt      # 运行依赖
├── requirements-dev.txt  # 开发依赖
├── pytest.ini           # pytest 配置
├── DESIGN.md            # 详细设计文档
└── CLAUDE.md            # 本文件
```

## Architecture

### Core Modules

**src/config.py** - 配置管理
- 配置文件位置：`~/.config/ai-translator/config.json`
- 管理多模型配置（provider, model, api_key, base_url, enabled, priority）
- 支持 fallback_enabled、fallback_retries、timeout 等全局设置

**src/history.py** - 历史记录管理
- 使用 `collections.deque` 实现固定长度队列（默认10条）
- 自动淘汰最旧记录
- 记录格式：`{original, translated, timestamp}`

**src/translator.py** - 翻译核心逻辑
- `is_single_word()`: 单词检测（支持连字符和撇号，如 e-mail, don't）
- `get_system_prompt()`: 根据文本类型生成不同的 system prompt
  - 单词：返回词性、释义、搭配、例句
  - 句子：返回简洁翻译
- `translate_with_openai_stream()`: OpenAI 流式 API 调用（支持自定义 base_url）
- `translate_with_anthropic_stream()`: Anthropic 流式 API 调用（支持自定义 base_url）
- `translate_stream_with_fallback()`: 多模型 fallback 机制
  - 按优先级尝试可用模型
  - 失败时自动切换到下一个模型
  - 使用 `yield from` 实现流式输出

### API Configuration

配置文件结构：
```json
{
  "models": [
    {
      "provider": "openai",
      "model": "glm-4.7",
      "api_key": "your-key",
      "base_url": "https://custom-api-endpoint.com/v3",
      "enabled": true,
      "priority": 1
    },
    {
      "provider": "anthropic",
      "model": "ark-code-latest",
      "api_key": "your-key",
      "base_url": "https://custom-api-endpoint.com",
      "enabled": true,
      "priority": 2
    }
  ],
  "fallback_enabled": true,
  "fallback_retries": 2,
  "timeout": 30
}
```

**Important**:
- `base_url` 是可选字段，用于兼容第三方 API 服务
- 优先级数字越小越优先（priority: 1 > priority: 2）
- 只有 `enabled: true` 的模型会被使用

## Development Commands

### Setup
```bash
pip install -r requirements.txt       # 安装运行依赖
pip install -r requirements-dev.txt   # 安装开发依赖
```

### Testing
```bash
# 运行所有单元测试（不需要 API key）
pytest tests/test_config.py tests/test_history.py -v

# 测试 API 配置和可用性（需要配置 API key）
python tests/test_api.py

# 测试单词和句子翻译（需要 API key）
python tests/test_word_translation.py

# 运行所有测试（包括需要 API key 的）
pytest tests/ -v

# 运行单个测试函数
pytest tests/test_config.py::test_get_config_dir -v

# 查看测试覆盖率
pytest tests/ --cov=src --cov-report=html
```

### Manual Testing
```bash
# 测试配置模块
python -m src.config

# 测试历史记录模块
python -m src.history

# 测试翻译模块基础功能
python -m src.translator
```

## Implementation Status

**Completed (Phases 1-5)**:
- ✅ 项目基础结构
- ✅ 配置管理模块（支持自定义 base_url）
- ✅ 历史记录模块
- ✅ 翻译逻辑基础（单词检测、提示词生成）
- ✅ OpenAI/Anthropic 流式 API 调用
- ✅ Fallback 机制

**Pending (Phases 6-13)**:
- 🔲 日志系统
- 🔲 macOS 权限检查
- 🔲 UI 弹窗
- 🔲 获取选中文本
- 🔲 快捷键监听（Ctrl+C+C）
- 🔲 菜单栏应用
- 🔲 集成和打包

## Key Design Patterns

### Stream Processing with Generator
所有翻译函数使用生成器（Generator）实现流式输出：
```python
def translate_with_openai_stream(...) -> Generator[str, None, None]:
    for chunk in stream:
        yield chunk.choices[0].delta.content

# Fallback 使用 yield from
yield from translate_with_openai_stream(...)
```

### Configuration-Driven Model Selection
模型选择完全由配置驱动：
```python
available_models = get_available_models(config)  # 筛选 enabled=true
available_models.sort(key=lambda m: m.get("priority", 999))  # 按优先级排序
```

### Context-Aware Prompts
根据输入类型生成不同的 prompt：
```python
if is_single_word(text):
    return detailed_word_explanation_prompt
else:
    return simple_translation_prompt
```

## Testing Notes

- 所有单元测试使用 `pytest`
- 配置模块测试使用 `tmp_path` 和 `monkeypatch` 避免影响真实配置
- API 测试需要有效的 API key，测试脚本位于 `tests/` 目录
- 使用 `logging` 模块记录 API 调用信息（当前输出到控制台）

## Gotchas & Common Issues

**配置相关：**
- 配置文件必须是有效的 JSON 格式，否则会回退到默认配置
- `base_url` 必须包含协议（https://），且结尾不要加 `/v1`（除非 API 要求）
- 优先级数字越小越优先：`priority: 1` 会在 `priority: 2` 之前尝试
- 必须至少有一个模型设置为 `enabled: true`

**API 调用：**
- 第三方 API（如智谱、字节）的 `base_url` 格式可能不同，需查看服务商文档
- OpenAI 兼容的 API 通常 base_url 格式为：`https://api.example.com/v1`
- Anthropic 兼容的 API 通常 base_url 格式为：`https://api.example.com`
- 超时设置（timeout）太短可能导致长文本翻译失败

**测试相关：**
- `tests/test_api.py` 和 `tests/test_word_translation.py` 需要真实的 API key 才能运行
- 单元测试（test_config.py, test_history.py）不需要 API key
- 首次运行测试前确保配置文件已正确设置

**单词检测：**
- 支持带连字符的单词（e-mail）和撇号（don't）
- 数字、标点符号会被视为句子，不会触发单词模式

## Configuration Management

**首次设置：**
```bash
# 1. 生成默认配置文件
python -m src.config

# 2. 编辑配置文件
open ~/.config/ai-translator/config.json  # macOS
# 或直接编辑：vim ~/.config/ai-translator/config.json

# 3. 至少配置一个模型：
#    - 填入 api_key
#    - 设置 enabled: true
#    - 可选：修改 base_url（用于第三方 API）

# 4. 验证配置
python tests/test_api.py
```

**配置行为：**
- 配置文件在首次调用 `load_config()` 时自动创建
- 如果不存在，返回默认配置（但不会自动保存）
- 如果格式错误，返回默认配置并打印错误信息
- 使用 `save_config(config)` 保存修改后的配置

**配置示例（第三方 API）：**
```json
{
  "models": [
    {
      "provider": "openai",
      "model": "glm-4-flash",
      "api_key": "your-zhipu-key-here",
      "base_url": "https://open.bigmodel.cn/api/paas/v4",
      "enabled": true,
      "priority": 1
    }
  ],
  "fallback_enabled": true,
  "timeout": 30
}
```

## Next Steps

参考 `DESIGN.md` 继续实现剩余阶段。关键里程碑：
1. 实现日志系统（Phase 6）- 日志文件输出和轮转
2. 实现 macOS 相关功能（Phase 7-11）- 权限、UI、快捷键、菜单栏
3. 集成所有模块（Phase 12）
4. 打包为 macOS 应用（Phase 13）
