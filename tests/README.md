# 测试文档

AI 翻译助手的测试套件，覆盖阶段1-11的所有功能。

## 测试文件结构

```
tests/
├── test_config.py         # 阶段2: 配置管理模块
├── test_history.py        # 阶段3: 历史记录模块
├── test_translator.py     # 阶段4-5: 翻译逻辑和Fallback机制
├── test_ui.py             # 阶段8: UI弹窗基础
├── test_app.py            # 阶段6,7,9,10: 日志、权限、剪贴板、快捷键
├── test_clipboard.py      # 阶段9: 剪贴板功能
├── test_integration.py    # 集成测试：所有模块协同工作
├── test_api.py            # API 连接和 Fallback 测试（需要API Key）
└── test_word_translation.py  # 翻译功能测试（需要API Key）
```

## 测试覆盖的功能

### 单元测试（不需要 API Key）

#### test_config.py - 阶段2: 配置管理模块
- ✅ 阶段2.1: 配置文件路径管理
  - 配置目录创建
  - 配置文件路径获取
  - 日志文件路径获取
- ✅ 阶段2.2: 默认配置生成
  - 默认配置结构验证
  - 必需字段检查
- ✅ 阶段2.3: 配置加载功能
  - 正常加载配置
  - 配置文件不存在时返回默认值
  - 无效JSON时返回默认值
- ✅ 阶段2.4: 配置保存功能
  - 保存并重新加载验证

#### test_history.py - 阶段3: 历史记录模块
- ✅ 阶段3.1: HistoryManager 类基础结构
  - 初始化测试
  - 添加记录
  - 获取记录顺序（最新在前）
  - 自动淘汰最旧记录
  - 清空历史记录
  - 时间戳处理
  - 返回独立副本

#### test_translator.py - 阶段4和阶段5: 翻译逻辑
- ✅ 阶段4.1: 单词检测功能
  - 单个单词检测
  - 带连字符的单词
  - 带撇号的单词
  - 句子检测
  - 数字检测
  - 空字符串处理
- ✅ 阶段4.2: 系统提示词生成
  - 单词提示词包含必需字段
  - 句子提示词生成
  - 提示词非空验证
- ✅ 阶段5.1: 模型配置排序和筛选
  - 获取可用模型
  - 过滤启用的模型
  - 按优先级排序

#### test_ui.py - 阶段8: UI弹窗基础
- ✅ 阶段8.1: 鼠标位置获取
  - 鼠标位置获取
  - 屏幕尺寸获取
- ✅ 阶段8.2: 弹窗位置计算
  - 基础位置计算
  - 基于鼠标位置的计算
  - 边界检查

#### test_app.py - 阶段6,7,9,10: 应用模块
- ✅ 阶段6: 日志系统
  - 日志系统设置
  - 日志文件创建
  - 日志记录功能
- ✅ 阶段7: macOS 权限检查
  - 辅助功能权限检查
- ✅ 阶段9: 获取选中文本
  - 剪贴板文本获取
- ✅ 阶段10: 快捷键监听
  - HotkeyListener 初始化
  - start/stop 方法存在性

#### test_clipboard.py - 阶段9: 剪贴板功能
- ✅ 模块导入测试
- ✅ 函数存在性和可调用性测试

#### test_integration.py - 集成测试
- ✅ 所有模块导入测试
- ✅ 各模块基础功能测试
- ✅ 跨模块协同工作测试

### API 测试（需要 API Key）

#### test_api.py - API 连接测试
- 配置文件测试
- OpenAI API 调用测试
- Anthropic API 调用测试
- Fallback 机制测试

#### test_word_translation.py - 翻译功能测试
- 单词翻译功能（详细解释）
- 句子翻译功能（简洁翻译）

## 运行测试

### 运行所有单元测试（不需要 API Key）
```bash
pytest tests/test_config.py tests/test_history.py tests/test_translator.py tests/test_ui.py tests/test_app.py tests/test_clipboard.py tests/test_integration.py -v
```

### 运行特定阶段的测试
```bash
# 阶段2: 配置管理
pytest tests/test_config.py -v

# 阶段3: 历史记录
pytest tests/test_history.py -v

# 阶段4-5: 翻译逻辑
pytest tests/test_translator.py -v

# 阶段8: UI 弹窗
pytest tests/test_ui.py -v

# 阶段6,7,9,10: 应用模块
pytest tests/test_app.py -v
```

### 运行 API 测试（需要配置 API Key）
```bash
# 首先配置 API Key
python -m src.config
# 编辑 ~/.config/ai-translator/config.json，填入 API Key

# 运行 API 测试
pytest tests/test_api.py -v -s

# 运行翻译功能测试
pytest tests/test_word_translation.py -v -s
```

### 运行所有测试（包括 API 测试）
```bash
pytest tests/ -v
```

## 测试统计

**总计**: 52 个测试
- **单元测试**: 45 个 ✅ (不需要 API Key)
- **API 测试**: 7 个 (需要 API Key)

### 按阶段分类
- 阶段1: 项目结构 (无需测试)
- 阶段2: 配置管理 - 7 个测试
- 阶段3: 历史记录 - 8 个测试
- 阶段4: 翻译逻辑基础 - 9 个测试
- 阶段5: Fallback机制 - 3 个测试
- 阶段6: 日志系统 - 2 个测试
- 阶段7: 权限检查 - 2 个测试
- 阶段8: UI 弹窗 - 4 个测试
- 阶段9: 剪贴板 - 3 个测试
- 阶段10: 快捷键 - 2 个测试
- 阶段11: 菜单栏应用 (需要手动测试)
- 集成测试 - 9 个测试
- API 测试 - 7 个测试

## 测试风格规范

所有测试文件遵循统一的风格：

1. **文件头注释**: 说明测试内容、对应阶段、运行方式
2. **导入风格**: 使用 pytest，从 src 模块导入
3. **函数命名**: `test_` 前缀，使用下划线分隔
4. **类命名**: `Test` 前缀，使用驼峰命名
5. **文档字符串**: 每个测试函数都有清晰的描述，包含阶段编号
6. **断言**: 使用 pytest 的 assert 语句
7. **主入口**: 包含 `if __name__ == "__main__"` 用于单独运行

## pytest 配置

项目使用 `pytest.ini` 配置：
```ini
[pytest]
pythonpath = .
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*

addopts =
    -v
    --tb=short
    --color=yes
```

**注意**: pytest 会自动将项目根目录添加到 Python 路径，所以测试文件中不需要手动 `sys.path.insert(0, ...)`。

## 故障排查

### pytest 找不到模块
确保在项目根目录运行测试：
```bash
cd /path/to/ai-translator
pytest tests/ -v
```

### API 测试失败
1. 检查配置文件：`~/.config/ai-translator/config.json`
2. 确认 API Key 正确
3. 确认至少有一个模型 `enabled: true`
4. 检查网络连接

### 测试覆盖率
```bash
# 安装 pytest-cov
pip install pytest-cov

# 生成覆盖率报告
pytest tests/ --cov=src --cov-report=html

# 查看报告
open htmlcov/index.html  # macOS
```

## CI/CD 集成

在持续集成环境中运行：
```bash
# 只运行不需要 API Key 的测试
pytest tests/test_config.py tests/test_history.py tests/test_translator.py tests/test_ui.py tests/test_app.py tests/test_clipboard.py tests/test_integration.py -v --tb=short
```

## 手动测试

以下功能需要手动测试：
- 完整的 UI 弹窗显示和交互
- Cmd+C+C 快捷键触发
- 菜单栏应用运行
- 流式翻译显示效果
- 窗口拖动功能
- 窗口外部点击关闭

运行主应用进行手动测试：
```bash
python -m src.app
```
