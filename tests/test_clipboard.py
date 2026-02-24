"""
剪贴板和选中文本获取功能测试

运行方式: python -m pytest tests/test_clipboard.py -v
"""

import pytest


def test_get_selected_text_import():
    """测试剪贴板模块是否可以正常导入"""
    from src.app import get_selected_text
    assert callable(get_selected_text)


def test_get_selected_text_function_exists():
    """测试 get_selected_text 函数存在且可调用"""
    from src.app import get_selected_text

    # 调用函数（可能返回 None 或文本，取决于剪贴板内容）
    result = get_selected_text()

    # 结果应该是字符串或 None
    assert result is None or isinstance(result, str)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
