"""
集成测试 - 阶段6至阶段11

测试内容:
- 阶段6: 日志系统
- 阶段7: macOS 权限检查
- 阶段8: UI 弹窗基础
- 阶段9: 获取选中文本
- 阶段10: 快捷键监听
- 阶段11: 菜单栏应用

运行方式: pytest tests/test_integration.py -v
"""

import pytest
import logging
import os


def test_import_all_modules():
    """测试所有模块是否可以正常导入"""
    from src import config
    from src import history
    from src import translator
    from src import ui
    from src import app
    # 如果导入成功就通过测试
    assert True


def test_config_module():
    """测试配置模块"""
    from src.config import load_config, get_config_dir

    config = load_config()
    assert isinstance(config, dict)
    assert "models" in config

    config_dir = get_config_dir()
    assert str(config_dir).endswith("ai-translator")


def test_history_module():
    """测试历史记录模块"""
    from src.history import HistoryManager

    history = HistoryManager(max_size=5)
    history.add_record("test", "测试")

    records = history.get_all()
    assert len(records) == 1
    assert records[0]["original"] == "test"


def test_translator_module():
    """测试翻译模块基础功能"""
    from src.translator import is_single_word, get_system_prompt, get_available_models
    from src.config import load_config

    # 测试单词检测
    assert is_single_word("hello") == True
    assert is_single_word("hello world") == False

    # 测试提示词生成
    prompt = get_system_prompt("test")
    assert isinstance(prompt, str)
    assert len(prompt) > 0

    # 测试模型筛选
    config = load_config()
    available = get_available_models(config)
    assert isinstance(available, list)


def test_logging_setup():
    """阶段6: 测试日志系统"""
    from src.app import setup_logging
    from src.config import get_config_dir

    setup_logging("DEBUG")

    # 测试日志文件是否创建
    log_file = os.path.join(get_config_dir(), "app.log")
    assert os.path.exists(log_file)

    # 写入测试日志
    logging.info("集成测试日志")


def test_check_accessibility_permission():
    """阶段7: 测试 macOS 权限检查功能"""
    from src.app import check_accessibility_permission

    # 函数应该返回布尔值
    result = check_accessibility_permission()
    assert isinstance(result, bool)


def test_ui_module_functions():
    """阶段8: 测试 UI 模块的基础函数"""
    from src.ui import get_screen_size, calculate_popup_position

    # 阶段8.1: 测试鼠标位置获取（通过屏幕尺寸获取）
    width, height = get_screen_size()
    assert width > 0
    assert height > 0

    # 阶段8.2: 测试弹窗位置计算
    x, y = calculate_popup_position(500, 400)
    assert x >= 0
    assert y >= 0


def test_get_selected_text_function():
    """阶段9: 测试获取选中文本功能"""
    from src.app import get_selected_text

    # 函数应该可以调用
    result = get_selected_text()
    # 结果应该是字符串或 None
    assert result is None or isinstance(result, str)


def test_hotkey_listener_class():
    """阶段10: 测试快捷键监听类"""
    from src.app import HotkeyListener

    # 测试类可以实例化
    listener = HotkeyListener(
        callback=lambda: None,
        interval_ms=500
    )

    assert listener is not None
    assert hasattr(listener, 'start')
    assert hasattr(listener, 'stop')


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
