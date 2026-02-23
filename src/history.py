"""
历史记录管理模块
使用固定长度队列管理翻译历史
"""
from collections import deque
from datetime import datetime
from typing import List, Dict, Optional


class HistoryManager:
    """历史记录管理器"""

    def __init__(self, max_size: int = 10):
        """
        初始化历史记录管理器

        Args:
            max_size: 最大记录数量
        """
        self.max_size = max_size
        self._records = deque(maxlen=max_size)

    def add_record(
        self,
        original_text: str,
        translated_text: str,
        timestamp: Optional[datetime] = None
    ) -> None:
        """
        添加翻译记录

        Args:
            original_text: 原文
            translated_text: 译文
            timestamp: 时间戳（可选，默认为当前时间）
        """
        if timestamp is None:
            timestamp = datetime.now()

        record = {
            "original": original_text,
            "translated": translated_text,
            "timestamp": timestamp.isoformat()
        }

        self._records.append(record)

    def get_all(self) -> List[Dict[str, str]]:
        """
        获取所有记录（最新的在前）

        Returns:
            List[Dict]: 记录列表
        """
        return list(reversed(self._records))

    def clear(self) -> None:
        """清空所有历史记录"""
        self._records.clear()

    def size(self) -> int:
        """
        获取当前记录数量

        Returns:
            int: 记录数量
        """
        return len(self._records)


if __name__ == "__main__":
    # 测试代码
    print("测试历史记录管理器")

    manager = HistoryManager(max_size=3)

    # 添加记录
    manager.add_record("Hello", "你好")
    manager.add_record("World", "世界")
    manager.add_record("Python", "派森")

    print(f"\n当前记录数: {manager.size()}")
    print("\n所有记录（最新在前）:")
    for i, record in enumerate(manager.get_all(), 1):
        print(f"{i}. {record['original']} -> {record['translated']}")

    # 添加超过最大数量的记录
    print("\n添加第4条记录（应该淘汰最旧的）")
    manager.add_record("Test", "测试")

    print(f"当前记录数: {manager.size()}")
    print("所有记录:")
    for i, record in enumerate(manager.get_all(), 1):
        print(f"{i}. {record['original']} -> {record['translated']}")

    # 清空
    print("\n清空历史记录")
    manager.clear()
    print(f"当前记录数: {manager.size()}")
