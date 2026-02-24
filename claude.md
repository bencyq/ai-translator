# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**AI 翻译助手** - macOS 菜单栏翻译应用，通过 `Cmd+C+C` 快捷键对选中文本进行 AI 翻译。

支持：
- OpenAI 和 Anthropic API 的流式翻译
- 自动 fallback 机制（模型失败时自动切换）
- 单词智能检测（单词返回详细解释，句子返回简洁翻译）
- 自定义 API base_url 支持（兼容第三方 API 服务）

## ⚠️ 已知问题 (Known Issues)

当前版本存在以下待修复问题：
1. **菜单栏图标**: 默认图标需要更换
2. **权限检查交互**: 点击"权限检查"后菜单项变灰且无法再次点击
3. **窗口关闭/复制**: 翻译窗口的关闭按钮和复制功能无响应
4. **窗口聚焦颜色**: 聚焦后按钮颜色与文字颜色冲突
5. **流式显示**: "翻译中" 提示未被流式内容正确覆盖
6. **菜单栏功能**: 部分菜单栏功能未经充分测试
7. 未能打包为单独应用

详细信息和诊断方法请参考 [故障排除](#troubleshooting) 章节。

## Quick Start

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 配置 API Key（首次运行时会自动创建配置文件）
python -m src.config  # 生成默认配置到 ~/.config/ai-translator/config.json

# 3. 编辑配置文件
vim ~/.config/ai-translator/config.json  # 填入 api_key, 设置 enabled: true

# 4. 测试 API 连接
python tests/test_api.py

# 5. 运行应用
python -m src.app
```

**环境要求：**
- Python 3.8+
- macOS（用于菜单栏和快捷键功能）

### 核心依赖

- **rumps** - macOS 菜单栏应用框架
- **pyobjc-framework-Quartz** - 获取鼠标位置和屏幕信息
- **pyobjc-framework-Cocoa** - macOS 系统交互（剪贴板、权限）
- **pynput** - 监听 Cmd+C+C 快捷键
- **openai** - OpenAI API 客户端（支持兼容接口）
- **anthropic** - Anthropic API 客户端（支持兼容接口）

## Directory Structure

```
ai-translator/
├── src/
│   ├── config.py       # 配置管理
│   ├── history.py      # 历史记录
│   ├── translator.py   # 翻译核心逻辑
│   ├── ui.py           # UI 弹窗 (tkinter)
│   └── app.py          # 主应用入口 (日志、权限、快捷键、菜单栏)
├── tests/
│   ├── test_config.py           # 配置模块单元测试
│   ├── test_history.py          # 历史记录单元测试
│   ├── test_api.py              # API 连接测试（需要 API key）
│   └── test_word_translation.py # 翻译功能测试（需要 API key）
├── requirements.txt      # 运行依赖
├── requirements-dev.txt  # 开发依赖
├── pytest.ini           # pytest 配置
├── setup.py             # py2app 打包配置
├── README.md            # 用户文档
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

# 测试日志系统和权限检查
python -m src.app

# 测试 UI 弹窗 (需要图形界面)
python -m src.ui
```

### Running the App
```bash
# 启动完整应用
python -m src.app

# 应用会在菜单栏显示 🌐 图标
# 使用 Cmd+C+C 快捷键翻译选中文本
```

## Implementation Status

**✅ 已完成 (Phases 1-13)** - 所有功能已实现:

**核心功能 (Phases 1-5)**:
- ✅ 项目基础结构
- ✅ 配置管理模块（支持自定义 base_url）
- ✅ 历史记录模块（固定长度队列）
- ✅ 翻译逻辑基础（单词检测、提示词生成）
- ✅ OpenAI/Anthropic 流式 API 调用
- ✅ Fallback 机制（多模型自动切换）

**应用功能 (Phases 6-13)**:
- ✅ 日志系统（文件轮转、5MB 限制、3 个备份）
- ✅ macOS 权限检查（辅助功能权限检测）
- ✅ UI 弹窗（tkinter 窗口、流式文本显示、可拖动）
- ✅ 获取剪贴板文本（AppleScript 集成）
- ✅ 快捷键监听（Cmd+C+C 检测、可配置间隔）
- ✅ 菜单栏应用（rumps 集成、后台运行）
- ✅ 集成所有功能（完整翻译工作流）
- ✅ 打包配置（setup.py + README.md）

**测试状态**:
- ✅ 所有单元测试通过 (15/15)
- ⚠️ 需要手动测试: UI 弹窗、快捷键、菜单栏应用、剪贴板获取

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

## Troubleshooting

### 查看日志

```bash
# 实时查看日志
tail -f ~/.config/ai-translator/app.log

# 查看最近100行
tail -n 100 ~/.config/ai-translator/app.log

# 搜索错误
grep ERROR ~/.config/ai-translator/app.log

# 搜索特定关键词
grep "翻译" ~/.config/ai-translator/app.log
```

### UI 窗口问题

**问题: 翻译窗口无法关闭或复制**
- **症状**: 点击关闭按钮(×)或复制按钮无响应
- **临时方案**: 使用 `Cmd+Q` 退出应用后重启
- **日志检查**: `tail -f ~/.config/ai-translator/app.log | grep "ui\|button"`
- **相关文件**: `src/ui.py:120-180` (按钮事件绑定和回调函数)
- **可能原因**: tkinter 事件循环冲突或按钮 command 绑定错误

**问题: "翻译中" 提示未被流式内容覆盖**
- **症状**: 收到流式翻译结果后，初始的 "翻译中..." 文本仍然保留
- **相关代码**: `src/ui.py` 的 `update_result()` 方法
- **可能原因**: 文本框 insert 位置计算错误，应该先 delete(1.0, END) 再插入新内容
- **日志关键字**: 搜索 "update_result" 或 "stream"
- **调试**: 检查 `update_result()` 是否正确清空文本框

**问题: 窗口聚焦后按钮颜色与文字颜色冲突**
- **症状**: 窗口获得焦点时，关闭和复制按钮的颜色变亮，与文字颜色重叠导致难以辨认
- **相关文件**: `src/ui.py:90-120` (按钮样式配置)
- **建议**: 检查 `activebackground` 和 `activeforeground` 参数设置

### 菜单栏问题

**问题: 权限检查后菜单项变灰且无法再次点击**
- **症状**: 点击菜单栏"权限检查"后，日志显示操作执行了，但菜单项保持灰色状态
- **临时方案**: 重启应用
- **诊断命令**:
  ```bash
  python -c "from src.app import check_accessibility; print(check_accessibility())"
  ```
- **相关文件**: `src/app.py:70-120` (权限检查逻辑和菜单项状态管理)
- **可能原因**:
  - 菜单项回调函数未正确返回
  - rumps 菜单项 `set_callback()` 或状态更新逻辑错误
  - 权限检查函数阻塞了主线程

**问题: 菜单栏图标不美观**
- **当前图标**: 🌐 emoji
- **建议**: 替换为自定义 PNG 图标（16x16 或 32x32）
- **修改位置**: `src/app.py` 的应用初始化代码

### 权限相关

**检查辅助功能权限**:
```bash
# 检查当前 Python 是否有辅助功能权限
python -c "from src.app import check_accessibility; print(check_accessibility())"

# 手动授予权限路径
# System Settings > Privacy & Security > Accessibility
# 添加 Terminal.app 或 Python.app
```

### API 调试

**测试 API 连接**:
```bash
# 测试所有配置的 API
python tests/test_api.py

# 测试单词翻译
python -c "from src.translator import translate_stream_with_fallback; print(list(translate_stream_with_fallback('hello')))"

# 测试句子翻译
python -c "from src.translator import translate_stream_with_fallback; print(list(translate_stream_with_fallback('Hello world')))"
```

**常见 API 错误**:
- **401 Unauthorized**: API key 错误或未设置
- **404 Not Found**: base_url 配置错误
- **Timeout**: 网络问题或 timeout 设置过短
- **No available models**: 所有模型的 `enabled` 都是 false

## Next Steps

**当前状态**: 核心功能已完成 ✅，UI 和交互细节待完善 ⚠️

**优先级修复列表**:
1. 🔴 **高优先级**: 修复翻译窗口关闭和复制功能（影响基本可用性）
2. 🔴 **高优先级**: 修复 “翻译中” 提示未被覆盖问题（影响用户体验）
3. 🟡 **中优先级**: 修复权限检查后菜单项状态问题
4. 🟡 **中优先级**: 修复窗口聚焦后的按钮颜色冲突
5. 🟢 **低优先级**: 替换菜单栏图标
6. 🟢 **低优先级**: 完整测试所有菜单栏功能

**测试检查清单**:
- ✅ 单元测试通过 (15/15)
- ⚠️ UI 窗口交互（关闭、复制、拖动）
- ⚠️ 快捷键触发 (Cmd+C+C)
- ⚠️ 流式翻译显示
- ⚠️ 菜单栏所有功能
- ⚠️ 权限检查流程

**打包发布** (在修复上述问题后):
```bash
# 安装打包工具
pip install py2app

# 打包为 macOS 应用
python setup.py py2app

# 生成的应用: dist/AI Translator.app
```

**详细设计文档**: 参考 `DESIGN.md` 了解完整的实现计划和架构设计。

---

## 已解决的问题

### ✅ 快捷键修改
- 已将 Ctrl+C+C 改为 Cmd+C+C（macOS 标准）
- 修改位置: `src/app.py`

### ✅ macOS 15+ tkinter 兼容性问题
- **问题**: `NSInvalidArgumentException: -[NSApplication macOSVersion]: unrecognized selector`
- **解决方案**: 在导入 tkinter 前设置 `os.environ['TK_SILENCE_DEPRECATION'] = '1'`
- **修改位置**: `src/ui.py:7-9`