"""
翻译模块单元测试 - 阶段4和阶段5

测试内容:
- 阶段4.1: 单词检测功能
- 阶段4.2: 系统提示词生成
- 阶段5.1: 模型配置排序和筛选

运行方式: pytest tests/test_translator.py -v
"""

import pytest
from src.translator import (
    is_single_word,
    get_system_prompt,
    get_available_models
)
from src.config import get_default_config


class TestWordDetection:
    """阶段4.1: 单词检测功能测试"""

    def test_single_word(self):
        """测试单个单词"""
        assert is_single_word("hello") is True
        assert is_single_word("world") is True
        assert is_single_word("Python") is True

    def test_hyphenated_word(self):
        """测试带连字符的单词"""
        assert is_single_word("e-mail") is True
        assert is_single_word("self-confidence") is True

    def test_apostrophe_word(self):
        """测试带撇号的单词"""
        assert is_single_word("don't") is True
        assert is_single_word("it's") is True

    def test_sentence(self):
        """测试句子（应返回 False）"""
        assert is_single_word("hello world") is False
        assert is_single_word("How are you?") is False

    def test_number(self):
        """测试数字（应返回 False）"""
        assert is_single_word("123") is False
        assert is_single_word("3.14") is False

    def test_empty_string(self):
        """测试空字符串"""
        assert is_single_word("") is False
        assert is_single_word("   ") is False


class TestSystemPrompt:
    """阶段4.2: 系统提示词生成测试"""

    def test_word_prompt_contains_required_fields(self):
        """测试单词提示词包含必需字段"""
        prompt = get_system_prompt("hello")
        assert "词性" in prompt
        assert "释义" in prompt
        assert "例句" in prompt

    def test_sentence_prompt(self):
        """测试句子提示词"""
        prompt = get_system_prompt("hello world")
        assert len(prompt) > 0
        # 句子提示词应该更简洁
        assert "简洁" in prompt or "翻译" in prompt

    def test_prompt_not_empty(self):
        """测试提示词不为空"""
        prompt = get_system_prompt("test")
        assert len(prompt) > 0
        assert isinstance(prompt, str)


class TestModelSelection:
    """阶段5.1: 模型配置排序和筛选测试"""

    def test_get_available_models(self):
        """测试获取可用模型"""
        config = get_default_config()
        available = get_available_models(config)

        assert isinstance(available, list)

    def test_filter_enabled_models(self):
        """测试只返回启用的模型"""
        config = get_default_config()

        # 禁用所有模型
        for model in config["models"]:
            model["enabled"] = False

        available = get_available_models(config)
        assert len(available) == 0

    def test_sort_by_priority(self):
        """测试按优先级排序"""
        config = get_default_config()

        # 设置不同的优先级
        if len(config["models"]) >= 2:
            config["models"][0]["enabled"] = True
            config["models"][0]["priority"] = 2
            config["models"][1]["enabled"] = True
            config["models"][1]["priority"] = 1

            available = get_available_models(config)

            if len(available) >= 2:
                # 优先级数字小的应该在前面
                assert available[0]["priority"] <= available[1]["priority"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
