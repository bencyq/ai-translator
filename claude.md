# AI 翻译助手 - 实现计划

## 项目概述

开发一款 macOS 菜单栏应用，支持通过 `Ctrl+C+C` 快捷键对选中文本进行 AI 翻译，使用 OpenAI 或 Anthropic API。

## 核心需求

| 功能项 | 需求描述 |
|--------|----------|
| 应用形式 | 菜单栏应用（Menu Bar App） |
| 触发方式 | Ctrl+C+C（快速按两次 Ctrl+C） |
| 翻译方向 | 自动检测源语言 → 中文 |
| 结果展示 | Spotlight 风格弹窗，**支持流式输出**，弹窗内可查看最近10条（可配置）历史记录 |
| API 支持 | 同时支持 OpenAI 和 Anthropic |
| 密钥存储 | **明文存储在配置文件**（~/.config/ai-translator/config.json） |
| Fallback | 自动切换可用模型，支持优先级配置 |
| 支持开机自启动 |

## 技术方案

### 技术栈

- **Python 3.8+**
- **rumps**: macOS 菜单栏应用框架
- **pynput**: 全局键盘监听
- **requests**: API 调用
- **py2app**: 打包为独立 .app
- **tkinter**: 弹窗UI + 流式输出效果

### 流式输出实现

```python
# 使用 SSE (Server-Sent Events) 接收流式响应
# tkinter 窗口中逐字显示，实现打字机效果
# 只显示译文
```

### 项目结构

```
ai-translator/
├── src/
│   ├── __init__.py
│   ├── app.py              # 主应用入口
│   ├── config.py           # 配置管理（明文JSON）
│   ├── translator.py       # 翻译逻辑 + 流式处理
│   ├── history.py          # 历史记录管理（内存存储）
│   └── ui.py               # tkinter 弹窗UI（流式输出 + 历史展示）
├── tests/
│   ├── __init__.py
│   ├── test_config.py      # 配置加载/保存测试
│   ├── test_translator.py  # 翻译逻辑 + fallback 测试
│   ├── test_history.py     # 历史记录管理测试
│   └── test_ui.py          # UI 组件测试（可选）
├── setup.py                # 打包配置
├── requirements.txt        # 依赖
├── requirements-dev.txt    # 开发依赖（pytest等）
└── README.md               # 使用说明
```

## 关键实现细节

### 1. 快捷键监听 (Ctrl+C+C)

```python
# 使用 pynput 监听全局键盘
# 检测 500ms 内连续两次 Ctrl+C
```

### 2. 获取选中文本

```python
# 使用 AppleScript 获取当前选中的文本
# 兼容大多数应用（浏览器、编辑器、PDF等）
```

**所需 macOS 权限：**
- ✅ **辅助功能权限** (Accessibility)：用于监听全局快捷键和获取选中文本
- ✅ **自动化权限** (Automation)：允许 AppleScript 控制其他应用

**权限检查与引导：**

1. **首次启动检测**
   ```python
   import subprocess

   def check_accessibility_permission():
       """检查是否已授予辅助功能权限"""
       script = '''
       tell application "System Events"
           return enabled of accessibility
       end tell
       '''
       result = subprocess.run(['osascript', '-e', script], capture_output=True)
       return result.stdout.strip() == b'true'
   ```

2. **权限不足时的引导弹窗**
   ```
   ┌───────────────────────────────────────┐
   │  AI Translator 需要授权               │
   ├───────────────────────────────────────┤
   │  为了获取选中文本，需要以下权限：     │
   │                                       │
   │  • 辅助功能 (Accessibility)            │
   │    用于检测快捷键和读取选中内容       │
   │                                       │
   │  • 自动化 (Automation)                │
   │    允许 AppleScript 操作文本          │
   ├───────────────────────────────────────┤
   │  [打开系统设置]  [稍后提醒]  [退出]   │
   └───────────────────────────────────────┘
   ```

3. **自动打开系统设置**
   ```python
   def open_accessibility_settings():
       """打开系统偏好设置 - 隐私与安全性 - 辅助功能"""
       subprocess.run([
           'open',
           'x-apple.systempreferences:com.apple.preference.security?Privacy_Accessibility'
       ])
   ```

4. **获取文本失败时的友好提示**
   ```
   ┌───────────────────────────────────┐
   │  ⚠️  无法获取选中文本             │
   ├───────────────────────────────────┤
   │  可能原因：                       │
   │  • 未授予辅助功能权限             │
   │  • 当前应用不支持文本选择         │
   │                                   │
   │  [检查权限]  [查看帮助]  [关闭]   │
   └───────────────────────────────────┘
   ```

**实现要点：**
- 应用启动时检查权限状态
- 权限不足时显示引导弹窗（不强制）
- 菜单栏中提供"权限检查"选项
- 每次获取文本失败时，检查是否权限问题

### 3. 流式弹窗UI

#### 3.0 UI 设计规格

**窗口尺寸：**
- 宽度：500px（固定）
- 高度：自适应内容，最小 200px，最大 600px
- 内容超出时显示滚动条

**显示位置：**
- 在鼠标指针处弹出（类似 Spotlight）
- 自动避免超出屏幕边界
- 如果指针靠近屏幕边缘，自动调整位置

```python
def get_popup_position():
    """计算弹窗位置（鼠标处，避免超出屏幕）"""
    from AppKit import NSEvent, NSScreen

    # 获取鼠标位置
    mouse_location = NSEvent.mouseLocation()
    x, y = mouse_location.x, mouse_location.y

    # 获取屏幕尺寸
    screen = NSScreen.mainScreen()
    screen_frame = screen.frame()

    # 窗口尺寸
    window_width, window_height = 500, 400

    # 调整位置避免超出屏幕
    if x + window_width > screen_frame.size.width:
        x = screen_frame.size.width - window_width - 20
    if y - window_height < 0:
        y = window_height + 20

    return int(x), int(y)
```

**视觉样式：**
- ✅ 圆角边框（10px 圆角）
- ✅ 阴影效果（提升层次感）
- ❌ 半透明毛玻璃（tkinter 实现复杂，v1.0 不支持）
- ✅ 淡入动画（可选，200ms 渐显）

**交互功能：**
- ✅ 支持拖动：点击窗口任意空白处可拖动
- ❌ 不支持缩放：保持固定宽度，高度自适应

**tkinter 实现示例：**
```python
import tkinter as tk
from tkinter import ttk

def create_translation_window():
    window = tk.Toplevel()
    window.title("")  # 无标题栏文字
    window.geometry("500x400")
    window.overrideredirect(True)  # 去掉系统标题栏

    # 圆角 + 阴影（macOS 原生支持）
    window.attributes('-alpha', 0.95)  # 轻微透明

    # 获取位置
    x, y = get_popup_position()
    window.geometry(f"+{x}+{y}")

    # 拖动功能
    def start_drag(event):
        window._drag_start_x = event.x
        window._drag_start_y = event.y

    def do_drag(event):
        x = window.winfo_x() + (event.x - window._drag_start_x)
        y = window.winfo_y() + (event.y - window._drag_start_y)
        window.geometry(f"+{x}+{y}")

    window.bind("<Button-1>", start_drag)
    window.bind("<B1-Motion>", do_drag)

    # ... 添加内容组件

    return window
```

**UI 布局：**
```python
# 使用 tkinter 在指针处创建弹窗
# 译文（黑色），逐字流式显示
# 按钮：关闭、复制译文、历史记录（点击展开历史列表）
```

### 3.1 历史记录功能

**存储方式：** 运行时内存存储（不持久化），应用重启后清空

**数据结构：**
```python
# 使用双端队列 (deque) 实现固定长度历史记录
from collections import deque

class HistoryManager:
    def __init__(self, max_size=10):
        self.history = deque(maxlen=max_size)  # 自动淘汰最旧记录

    def add_record(self, original_text, translated_text, timestamp):
        """添加新记录到历史"""
        self.history.append({
            "original": original_text,
            "translated": translated_text,
            "timestamp": timestamp,
            "id": str(uuid.uuid4())[:8]  # 短UUID用于UI展示
        })

    def get_all(self):
        """获取所有历史记录（最新在前）"""
        return list(reversed(self.history))

    def clear(self):
        """清空历史记录"""
        self.history.clear()
```

**UI 交互设计：**

1. **主弹窗布局：**
   ```
   ┌────────────────────────────┐
   │  [译文区域 - 流式显示]      │
   │  ...                       │
   ├────────────────────────────┤
   │ [复制译文] [历史▼] [关闭]  │
   └────────────────────────────┘
   ```

2. **点击"历史"按钮后展开：**
   ```
   ┌────────────────────────────┐
   │  [当前译文]                │
   ├────────────────────────────┤
   │ 历史记录 (最近10条)        │
   │ ┌──────────────────────┐  │
   │ │ 2026-02-23 14:30     │  │
   │ │ Hello → 你好          │◄─ 可点击展开详情
   │ ├──────────────────────┤  │
   │ │ 2026-02-23 14:25     │  │
   │ │ Thank you → 谢谢你    │  │
   │ └──────────────────────┘  │
   │ [清空历史]               │
   ├────────────────────────────┤
   │ [复制译文] [历史▲] [关闭]  │
   └────────────────────────────┘
   ```

3. **点击历史条目后：**
   ```
   ┌────────────────────────────┐
   │  原文: Hello world         │
   │  ────────────────────      │
   │  译文: 你好世界            │
   ├────────────────────────────┤
   │  [复制原文] [复制译文]     │
   │  [返回列表]                │
   └────────────────────────────┘
   ```

**支持的操作：**
- ✅ 查看历史记录列表（时间倒序）
- ✅ 点击历史条目查看完整原文和译文
- ✅ 复制历史记录中的原文或译文
- ✅ 清空全部历史（需确认）
- ❌ 单条删除（简化设计，仅支持全部清空）
- ❌ 搜索/过滤（v1.0 不支持）

**实现要点：**
- 使用 `collections.deque` 自动管理队列长度
- 每次翻译成功后自动添加到历史
- 历史记录仅在内存中，重启应用后清空
- 历史列表使用 `ttk.Treeview` 或简单的 `Listbox` 实现
- 点击历史条目时，替换当前弹窗内容显示历史详情

**UI 尺寸说明：**
- 弹窗宽度固定 500px，高度根据内容自适应（200px - 600px）
- 历史列表展开时，列表区域最大 300px 高度，超出可滚动
- 单行历史条目高度 40px，显示时间和摘要（前30字）

### 4. 单词模式特殊处理

当检测到选中文本为**单个单词**（仅包含字母，无空格和标点）时，在系统提示词中追加指令：

```python
# 判断是否为单个单词
def is_single_word(text):
    return text.strip().isalpha() and len(text.split()) == 1

# 提示词追加逻辑
if is_single_word(selected_text):
    system_prompt += "\n请解释该单词的常见含义、词性以及常用搭配。"
```

**效果：**
- 普通文本：直接翻译
- 单个单词：除翻译外，额外提供词义解释、词性、常用搭配等学习信息

### 5. API 调用（流式）

### 5.1 API 调用与 Fallback 机制

```python
# 模型调用优先级排序（按 priority 字段升序）
# 当高优先级模型调用失败时，自动 fallback 到下一优先级
# 支持重试机制，每个模型可配置重试次数
# 流式输出过程中出错可无缝切换模型
```

#### Fallback 策略：

| 场景 | 处理方式 |
|------|----------|
| API 超时 | 标记当前模型不可用，切换下一优先级 |
| 认证失败 | 跳过该模型，记录错误日志 |
| 速率限制 | 等待后重试，超过重试次数则切换 |
| 流式中断 | 保留已输出内容，尝试用下一模型继续 |
| 全部失败 | 提示用户检查配置或网络 |

#### 模型优先级配置示例：

```python
# 优先级数字越小，优先级越高
models = [
    {"provider": "openai", "model": "gpt-4o", "priority": 1},      # 首选
    {"provider": "anthropic", "model": "claude-3-opus", "priority": 2},  # 备选1
    {"provider": "openai", "model": "gpt-3.5-turbo", "priority": 3},    # 备选2
]
```

### 6. 错误处理与用户反馈

#### 6.1 错误分类与处理策略

| 错误类型 | 处理策略 | 用户反馈 |
|---------|---------|---------|
| **网络超时** | 自动重试 2 次，间隔 1s → fallback 到下一模型 | 重试期间显示"正在连接..."，失败后弹窗提示 |
| **API 认证失败** | 跳过当前模型，直接尝试下一模型 | 菜单栏显示警告图标，点击查看详情 |
| **速率限制 (429)** | 等待 5s 后重试 1 次 → fallback | 弹窗显示"请求过于频繁，正在重试..." |
| **流式中断** | 自动切换到下一优先级模型，重新翻译 | 无感切换（用户不察觉） |
| **全部模型失败** | 显示错误弹窗，提供"检查配置"按钮 | 弹窗提示 + macOS 通知 |
| **文本获取失败** | 提示用户重新选中文本 | macOS 通知："未检测到选中文本" |
| **配置文件损坏** | 使用默认配置 + 警告 | 启动时弹窗提示修复 |

#### 6.2 日志系统

**日志配置：**
```python
import logging
from logging.handlers import RotatingFileHandler

# 日志文件路径：~/.config/ai-translator/app.log
# 最大 5MB，保留 3 个备份文件
log_path = os.path.expanduser("~/.config/ai-translator/app.log")
handler = RotatingFileHandler(log_path, maxBytes=5*1024*1024, backupCount=3)

# 日志格式
formatter = logging.Formatter(
    '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# 日志级别可配置（DEBUG/INFO/WARNING/ERROR）
logging.basicConfig(
    level=logging.INFO,  # 默认 INFO，可在配置文件中修改
    handlers=[handler]
)
```

**记录内容：**
- API 调用成功/失败（包含模型、耗时、token 数）
- fallback 切换事件
- 网络错误详情
- 配置加载/保存操作
- 用户触发翻译的时间戳

**示例日志：**
```
2026-02-23 14:30:15 - translator - INFO - Translation started, text_length=42
2026-02-23 14:30:16 - translator - WARNING - OpenAI gpt-4o timeout, retrying...
2026-02-23 14:30:18 - translator - ERROR - OpenAI gpt-4o failed after 2 retries
2026-02-23 14:30:18 - translator - INFO - Fallback to Anthropic claude-3-opus
2026-02-23 14:30:20 - translator - INFO - Translation completed in 5.2s
```

#### 6.3 用户反馈界面

**弹窗错误提示设计：**
```
┌───────────────────────────────┐
│  ⚠️  翻译失败                 │
├───────────────────────────────┤
│  所有模型均不可用，请检查：    │
│  • 网络连接是否正常            │
│  • API Key 是否有效            │
│  • 账户余额是否充足            │
├───────────────────────────────┤
│  [查看日志] [检查配置] [关闭]  │
└───────────────────────────────┘
```

**macOS 通知示例：**
- 成功：不显示通知（避免干扰）
- 失败：显示通知 "AI Translator: 翻译失败，点击查看详情"

#### 6.4 流式中断恢复机制

```python
def stream_translate_with_fallback(text, models):
    """带 fallback 的流式翻译"""
    for model in sorted(models, key=lambda m: m['priority']):
        try:
            for chunk in api.stream_translate(text, model):
                yield chunk  # 流式输出
            return  # 成功则退出
        except StreamInterruptedException:
            logging.warning(f"{model['model']} stream interrupted, fallback")
            yield "\n[正在切换模型...]\n"  # 可选：显示切换提示
            continue  # 尝试下一模型
        except Exception as e:
            logging.error(f"{model['model']} failed: {e}")
            continue

    # 全部失败
    raise TranslationFailedException("所有模型均不可用")
```

### 7. 性能与资源管理

#### 7.1 防抖机制（Debounce）

**问题：** 用户快速多次按下 Ctrl+C+C 可能导致重复翻译

**解决方案：** 实现请求取消机制，只执行最后一次触发

```python
import threading

class TranslationManager:
    def __init__(self):
        self.current_task = None
        self.task_lock = threading.Lock()

    def translate(self, text):
        """取消之前的任务，执行新任务"""
        with self.task_lock:
            # 取消正在执行的任务
            if self.current_task and self.current_task.is_alive():
                self.current_task.cancel()
                logging.info("Previous translation cancelled")

            # 创建新任务
            self.current_task = threading.Thread(
                target=self._do_translate,
                args=(text,)
            )
            self.current_task.start()

    def _do_translate(self, text):
        """实际翻译逻辑（可被取消）"""
        # 检查是否已取消
        if threading.current_thread().cancelled:
            return
        # ... 执行翻译
```

**效果：**
- 用户快速按 3 次 Ctrl+C+C → 只翻译最后一次选中的文本
- 避免 API 浪费和多窗口混乱

#### 7.2 窗口生命周期管理

**策略：** 每次翻译创建新窗口，关闭后销毁

```python
def show_translation_window(text, translation):
    """每次调用创建新的 tkinter 窗口"""
    window = tk.Toplevel()  # 使用 Toplevel 而非 Tk()
    window.title("AI Translator")

    # ... 窗口内容

    def on_close():
        window.destroy()  # 完全销毁窗口对象
        logging.info("Translation window closed")

    window.protocol("WM_DELETE_WINDOW", on_close)
    window.mainloop()
```

**优点：**
- 实现简单，无状态残留
- 适合低频使用场景

**注意事项：**
- 避免在主线程创建窗口（会阻塞菜单栏）
- 使用 `threading` 或 `multiprocessing` 创建窗口

#### 7.3 资源占用目标

| 指标 | 目标值 | 测量方法 |
|-----|--------|---------|
| **内存占用** | < 100MB | 空闲时通过 Activity Monitor 查看 |
| **CPU 使用率** | 空闲时 < 1% | 不翻译时的 CPU 占用 |
| **启动时间** | < 3s | 从运行到菜单栏图标出现的时间 |
| **翻译响应** | 首字显示 < 2s | 按下快捷键到弹窗显示第一个字符 |

**优化措施：**

1. **延迟加载依赖**
   ```python
   # 启动时不加载 API 客户端，首次翻译时再加载
   def get_api_client():
       global _api_client
       if _api_client is None:
           _api_client = OpenAI(api_key=...)  # 延迟初始化
       return _api_client
   ```

2. **限制历史记录大小**
   ```python
   # 使用 deque(maxlen=10) 自动限制内存占用
   # 避免无限增长
   ```

3. **及时释放 tkinter 资源**
   ```python
   # 窗口关闭后立即调用 destroy()
   # 不要保留窗口引用
   ```

4. **使用轻量级 HTTP 库**
   ```python
   # 考虑使用 httpx 替代 requests（可选）
   # 或直接使用官方 SDK（openai, anthropic）
   ```

### 8. 开机自启动

**实现方式：** 使用 macOS Login Items（系统登录项）

**技术方案：** py2app 打包时配置 `LSUIElement` 实现后台启动

**配置步骤：**

1. **setup.py 中配置 Info.plist**
   ```python
   # setup.py
   APP = ['src/app.py']
   OPTIONS = {
       'argv_emulation': False,
       'plist': {
           'LSUIElement': True,  # 后台运行，不显示 Dock 图标
           'CFBundleName': 'AI Translator',
           'CFBundleDisplayName': 'AI Translator',
           'CFBundleIdentifier': 'com.aitranslator.app',
           'CFBundleVersion': '1.0.0',
           'NSAppleEventsUsageDescription': '用于获取选中文本',
       }
   }

   setup(
       app=APP,
       options={'py2app': OPTIONS},
       setup_requires=['py2app'],
   )
   ```

2. **首次启动时自动添加到登录项**
   ```python
   import subprocess
   import os

   def enable_auto_start():
       """将应用添加到 macOS 登录项"""
       app_path = os.path.abspath(sys.argv[0])

       # 使用 osascript 添加到登录项
       script = f'''
       tell application "System Events"
           make new login item at end with properties {{
               path:"{app_path}",
               hidden:false,
               name:"AI Translator"
           }}
       end tell
       '''
       subprocess.run(['osascript', '-e', script])

   def is_auto_start_enabled():
       """检查是否已添加到登录项"""
       script = '''
       tell application "System Events"
           get the name of every login item
       end tell
       '''
       result = subprocess.run(['osascript', '-e', script], capture_output=True, text=True)
       return "AI Translator" in result.stdout

   # 首次启动时检查并添加
   if not is_auto_start_enabled():
       enable_auto_start()
       logging.info("Auto-start enabled")
   ```

**用户控制方式：**
- 默认启用开机启动
- 用户可在 "系统设置 → 用户与群组 → 登录项" 中手动移除
- v1.0 不在应用内提供开关（简化设计）

**可选增强（v2.0）：**
- 菜单栏中添加 "开机启动" 复选框
- 通过 Python 代码控制添加/移除登录项

### 9. 配置管理（明文JSON）

```python
# 配置文件路径：~/.config/ai-translator/config.json
# {
#   "log_level": "INFO",  # DEBUG/INFO/WARNING/ERROR
#   "models": [
#     {
#       "provider": "openai",
#       "api_key": "sk-...",
#       "model": "gpt-4o",
#       "priority": 1,
#       "enabled": true
#     },
#     {
#       "provider": "anthropic",
#       "api_key": "sk-ant-...",
#       "model": "claude-3-opus-20240229",
#       "priority": 2,
#       "enabled": true
#     },
#     {
#       "provider": "openai",
#       "api_key": "sk-...",
#       "model": "gpt-3.5-turbo",
#       "priority": 3,
#       "enabled": true
#     }
#   ],
#   "fallback_enabled": true,
#   "fallback_retries": 2,
#   "timeout": 30
# }
```

## 文件修改计划

| 文件路径 | 操作 | 说明 |
|----------|------|------|
| `ai-translator/` | 创建目录 | 项目根目录 |
| `ai-translator/src/app.py` | 新建 | 主应用入口 |
| `ai-translator/src/config.py` | 新建 | 配置管理（明文JSON） |
| `ai-translator/src/translator.py` | 新建 | 翻译逻辑 + 流式处理 + fallback |
| `ai-translator/src/history.py` | 新建 | 历史记录管理（内存deque） |
| `ai-translator/src/ui.py` | 新建 | tkinter 弹窗UI（流式输出 + 历史展示） |
| `ai-translator/tests/` | 创建目录 | 测试文件目录 |
| `ai-translator/tests/test_config.py` | 新建 | 配置管理测试 |
| `ai-translator/tests/test_translator.py` | 新建 | 翻译逻辑测试 |
| `ai-translator/tests/test_history.py` | 新建 | 历史记录测试 |
| `ai-translator/setup.py` | 新建 | 打包配置 |
| `ai-translator/requirements.txt` | 新建 | 运行依赖列表 |
| `ai-translator/requirements-dev.txt` | 新建 | 开发依赖（pytest, pytest-mock等） |
| `ai-translator/README.md` | 新建 | 使用说明 |

## 依赖安装

**运行依赖 (requirements.txt)：**
```bash
pip install rumps pynput requests py2app openai anthropic

# 注：logging 是 Python 标准库，无需额外安装
```

**开发依赖 (requirements-dev.txt)：**
```bash
pip install pytest pytest-mock pytest-cov
```

## 开发工作流程

```bash
# 开发模式运行（不打包）
python -m ai_translator.app

# 或者安装为可编辑模式
pip install -e .
python -m ai_translator
```

## 测试验证

### 自动化测试

```bash
# 安装开发依赖
pip install -r requirements-dev.txt

# 运行所有测试
pytest tests/ -v

# 运行特定测试文件
pytest tests/test_translator.py -v

# 测试覆盖率
pytest --cov=src tests/
```

**测试文件说明：**

| 测试文件 | 测试内容 |
|---------|---------|
| `test_config.py` | 配置文件加载、保存、默认值、错误处理 |
| `test_translator.py` | API 调用、fallback 机制、流式输出、错误重试 |
| `test_history.py` | 添加记录、获取记录、队列长度限制、清空操作 |
| `test_ui.py` | UI 组件创建（可选，tkinter 测试较复杂）|

**测试用例示例：**

```python
# tests/test_history.py
def test_history_max_size():
    """测试历史记录自动淘汰"""
    history = HistoryManager(max_size=3)
    for i in range(5):
        history.add_record(f"text{i}", f"translation{i}", datetime.now())

    assert len(history.get_all()) == 3
    assert history.get_all()[0]["original"] == "text4"  # 最新的在前

# tests/test_translator.py
def test_fallback_on_timeout(mocker):
    """测试超时后自动 fallback"""
    mock_api = mocker.patch('src.translator.call_api')
    mock_api.side_effect = [TimeoutError, "翻译结果"]  # 第一次超时，第二次成功

    result = translate_with_fallback("test", models)
    assert result == "翻译结果"
```

### 手动验证步骤

```bash
# 1. 运行应用
python -m ai_translator.app

# 2. 选中任意文本，按 Ctrl+C+C
# 3. 确认弹窗出现并显示翻译结果
# 4. 点击"历史"按钮，确认历史记录正常显示
# 5. 测试网络错误场景（断网后翻译）
# 6. 检查日志文件：~/.config/ai-translator/app.log
```

**验证检查清单：**

- [ ] 菜单栏图标正常显示
- [ ] Ctrl+C+C 能触发翻译
- [ ] 流式输出逐字显示
- [ ] 历史记录功能正常
- [ ] 错误提示清晰友好
- [ ] 日志文件正确记录
- [ ] 资源占用符合目标（< 100MB）

## 打包命令

```bash
python setup.py py2app
```

生成 `dist/AI Translator.app`，可直接复制到 Applications 文件夹。

## 首次运行流程

1. **启动应用**
   - 菜单栏出现 AI Translator 图标
   - 自动检查辅助功能权限

2. **权限引导（如需要）**
   - 弹窗提示授权需求
   - 点击"打开系统设置"按钮
   - 在系统设置中勾选 AI Translator

3. **配置 API Key**
   - 点击菜单栏图标 → "设置"
   - 输入 OpenAI 或 Anthropic API Key
   - 保存配置

4. **首次翻译**
   - 选中任意文本
   - 按 Ctrl+C+C
   - 弹窗显示翻译结果

## 验证计划

1. 运行应用后，菜单栏出现图标
2. 权限检查弹窗正常显示（首次运行）
3. 按 Ctrl+C+C，能获取选中文本
4. 弹窗显示译文，逐字流式输出
5. 历史记录功能正常工作
6. 在设置中可配置 API Key 和选择服务商
7. 打包后的 .app 可以独立运行

## 关于流式输出的说明

**实现方式：**
- 使用 OpenAI/Anthropic 的流式 API (stream=True)
- 通过 Server-Sent Events (SSE) 接收分块响应
- tkinter 窗口中使用 `after()` 方法实现逐字显示效果

**难度评估：** 中等
- API 流式调用：标准功能，无难度
- SSE 解析：需要简单处理
- tkinter 动态更新：需要注意线程安全

**预期效果：** 类似 ChatGPT 的打字机效果，译文逐字出现，提升用户体验。

## 后续可扩展功能

- 历史记录持久化（SQLite 或 JSON 文件）
- 历史记录搜索/过滤功能
- 单条历史删除
- 更多目标语言选择
- 翻译结果朗读
- 快捷键自定义
- 划词翻译模式
- 智能模型选择（根据文本长度/复杂度自动选模型）
- 模型健康检查与自动恢复
- 应用内开机启动开关
- 半透明毛玻璃弹窗效果
