"""
应用模块单元测试 - 阶段6至阶段11

测试内容:
- 阶段6: 日志系统
- 阶段7: macOS 权限检查
- 阶段9: 获取选中文本
- 阶段10: 快捷键监听

运行方式: pytest tests/test_app.py -v
"""

import pytest
import os
import logging


def test_setup_logging():
    """阶段6: 测试日志系统设置"""
    from src.app import setup_logging
    from src.config import get_config_dir

    setup_logging("DEBUG")

    # 验证日志文件创建
    log_file = os.path.join(get_config_dir(), "app.log")
    assert os.path.exists(log_file)

    # 验证日志记录
    logger = logging.getLogger("test")
    logger.info("测试日志消息")


def test_check_accessibility_permission():
    """阶段7: 测试辅助功能权限检查"""
    from src.app import check_accessibility_permission

    result = check_accessibility_permission()
    assert isinstance(result, bool)


def test_get_selected_text():
    """阶段9: 测试获取选中文本功能"""
    from src.app import get_selected_text

    # 测试函数可以调用
    result = get_selected_text()

    # 结果应该是字符串或 None
    assert result is None or isinstance(result, str)


def test_hotkey_listener_initialization():
    """阶段10: 测试快捷键监听器初始化"""
    from src.app import HotkeyListener

    callback_called = []

    def test_callback():
        callback_called.append(True)

    listener = HotkeyListener(
        callback=test_callback,
        interval_ms=500
    )

    # 验证对象创建成功
    assert listener is not None
    assert hasattr(listener, 'start')
    assert hasattr(listener, 'stop')


def test_hotkey_listener_start_stop():
    """阶段10: 测试快捷键监听器启动和停止"""
    import time
    from src.app import HotkeyListener

    callback_called = []

    def test_callback():
        callback_called.append(True)

    listener = HotkeyListener(
        callback=test_callback,
        interval_ms=500
    )

    # 启动监听器（内部已经在后台线程运行）
    listener.start()

    # 等待监听器启动
    time.sleep(0.3)

    # 验证监听器内部线程正在运行
    assert listener.listener.running

    # 停止监听器
    listener.stop()

    # 等待线程结束
    time.sleep(0.3)

    # 验证监听器已停止
    assert not listener.listener.running


def test_hotkey_listener_callback_not_triggered_without_input():
    """阶段10: 测试没有键盘输入时回调不会被触发"""
    import time
    from src.app import HotkeyListener

    callback_called = []

    def test_callback():
        callback_called.append(True)

    listener = HotkeyListener(
        callback=test_callback,
        interval_ms=500
    )

    # 启动监听器
    listener.start()

    # 等待一段时间（没有键盘输入）
    time.sleep(0.8)

    # 停止监听器
    listener.stop()
    time.sleep(0.2)

    # 验证回调没有被触发
    assert len(callback_called) == 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
