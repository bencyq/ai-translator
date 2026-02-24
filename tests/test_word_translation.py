"""
测试单词翻译功能

运行方式: python -m pytest tests/test_word_translation.py -v -s
注意: 此测试需要配置有效的 API Key
"""

from src.config import load_config
from src.translator import translate_stream_with_fallback, is_single_word

def test_word_translation():
    """测试单词翻译（应该返回详细解释）"""
    config = load_config()

    test_word = "example"

    print("=" * 60)
    print("测试单词翻译功能")
    print("=" * 60)
    print(f"\n检测到单词: {is_single_word(test_word)}")
    print(f"测试单词: {test_word}")
    print("\n翻译结果:\n")

    try:
        for chunk in translate_stream_with_fallback(test_word, config):
            print(chunk, end='', flush=True)
        print("\n")
        print("✓ 单词翻译成功")
    except Exception as e:
        print(f"\n✗ 翻译失败: {e}")


def test_sentence_translation():
    """测试句子翻译（应该返回简洁翻译）"""
    config = load_config()

    test_sentence = "The quick brown fox jumps over the lazy dog."

    print("\n" + "=" * 60)
    print("测试句子翻译功能")
    print("=" * 60)
    print(f"\n检测到单词: {is_single_word(test_sentence)}")
    print(f"测试句子: {test_sentence}")
    print("\n翻译结果:\n")

    try:
        for chunk in translate_stream_with_fallback(test_sentence, config):
            print(chunk, end='', flush=True)
        print("\n")
        print("✓ 句子翻译成功")
    except Exception as e:
        print(f"\n✗ 翻译失败: {e}")


if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v", "-s"])
