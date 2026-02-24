"""
UI 模块单元测试 - 阶段8

测试内容:
- 阶段8.1: 鼠标位置获取
- 阶段8.2: 弹窗位置计算
- 阶段8.3: 基础 tkinter 弹窗
- 阶段8.4: 文本显示区域

运行方式: pytest tests/test_ui.py -v
"""

import pytest


def test_get_mouse_position():
    """阶段8.1: 测试鼠标位置获取"""
    from src.ui import get_mouse_position

    x, y = get_mouse_position()

    # 坐标应该是整数（y可能为负数，因为macOS坐标系统）
    assert isinstance(x, int)
    assert isinstance(y, int)


def test_get_screen_size():
    """阶段8.1: 测试屏幕尺寸获取"""
    from src.ui import get_screen_size

    width, height = get_screen_size()

    # 屏幕尺寸应该大于0
    assert width > 0
    assert height > 0
    assert isinstance(width, int)
    assert isinstance(height, int)


def test_calculate_popup_position():
    """阶段8.2: 测试弹窗位置计算"""
    from src.ui import calculate_popup_position

    popup_width = 500
    popup_height = 400

    x, y = calculate_popup_position(popup_width, popup_height)

    # 位置应该是非负数
    assert isinstance(x, int)
    assert isinstance(y, int)
    assert x >= 0
    assert y >= 0


def test_calculate_popup_position_with_mouse():
    """阶段8.2: 测试基于鼠标位置的弹窗位置计算"""
    from src.ui import calculate_popup_position, get_mouse_position, get_screen_size

    popup_width = 500
    popup_height = 400

    x, y = calculate_popup_position(popup_width, popup_height)
    mouse_x, mouse_y = get_mouse_position()
    screen_w, screen_h = get_screen_size()

    # 弹窗不应该超出屏幕边界
    assert x + popup_width <= screen_w
    assert y + popup_height <= screen_h


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
