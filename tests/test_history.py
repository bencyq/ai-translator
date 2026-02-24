"""
历史记录模块单元测试 - 阶段3

测试内容:
- 阶段3.1: HistoryManager 类基础结构

运行方式: pytest tests/test_history.py -v
"""

import pytest
from datetime import datetime
from src.history import HistoryManager


def test_history_manager_initialization():
    """阶段3.1: 测试历史记录管理器初始化"""
    manager = HistoryManager(max_size=5)
    assert manager.size() == 0
    assert manager.max_size == 5


def test_add_record():
    """测试添加记录"""
    manager = HistoryManager()

    manager.add_record("Hello", "你好")
    assert manager.size() == 1

    manager.add_record("World", "世界")
    assert manager.size() == 2


def test_get_all_records_order():
    """测试获取记录顺序（最新在前）"""
    manager = HistoryManager()

    manager.add_record("First", "第一")
    manager.add_record("Second", "第二")
    manager.add_record("Third", "第三")

    records = manager.get_all()

    # 最新的应该在最前面
    assert records[0]["original"] == "Third"
    assert records[1]["original"] == "Second"
    assert records[2]["original"] == "First"


def test_auto_eviction():
    """测试自动淘汰最旧记录"""
    manager = HistoryManager(max_size=3)

    # 添加3条记录
    manager.add_record("First", "第一")
    manager.add_record("Second", "第二")
    manager.add_record("Third", "第三")

    assert manager.size() == 3

    # 添加第4条，应该淘汰最旧的
    manager.add_record("Fourth", "第四")

    assert manager.size() == 3

    records = manager.get_all()

    # "First" 应该被淘汰了
    originals = [r["original"] for r in records]
    assert "First" not in originals
    assert "Second" in originals
    assert "Third" in originals
    assert "Fourth" in originals


def test_clear_history():
    """测试清空历史记录"""
    manager = HistoryManager()

    manager.add_record("Test1", "测试1")
    manager.add_record("Test2", "测试2")

    assert manager.size() == 2

    manager.clear()

    assert manager.size() == 0
    assert manager.get_all() == []


def test_record_with_custom_timestamp():
    """测试使用自定义时间戳"""
    manager = HistoryManager()

    custom_time = datetime(2024, 1, 1, 12, 0, 0)
    manager.add_record("Test", "测试", timestamp=custom_time)

    records = manager.get_all()
    assert len(records) == 1
    assert "2024-01-01" in records[0]["timestamp"]


def test_record_with_auto_timestamp():
    """测试自动生成时间戳"""
    manager = HistoryManager()

    before = datetime.now()
    manager.add_record("Test", "测试")
    after = datetime.now()

    records = manager.get_all()
    record_time = datetime.fromisoformat(records[0]["timestamp"])

    # 时间戳应该在添加记录前后之间
    assert before <= record_time <= after


def test_get_all_returns_copy():
    """测试 get_all 返回的是独立的列表"""
    manager = HistoryManager()

    manager.add_record("Test", "测试")

    records1 = manager.get_all()
    records2 = manager.get_all()

    # 应该是不同的对象
    assert records1 is not records2
