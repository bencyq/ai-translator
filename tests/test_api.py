"""
测试 API 配置和可用性

运行方式: python -m pytest tests/test_api.py -v -s
注意: 此测试需要配置有效的 API Key
"""
import pytest
import logging
from src.config import load_config, save_config, get_default_config
from src.translator import translate_stream_with_fallback

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def test_config():
    """测试配置文件"""
    print("=" * 60)
    print("测试 1: 配置文件")
    print("=" * 60)

    # 获取并保存配置
    config = get_default_config()
    print("\n当前配置:")
    print(f"  OpenAI 模型: {config['models'][0]['model']}")
    print(f"  OpenAI Base URL: {config['models'][0]['base_url']}")
    print(f"  OpenAI 已启用: {config['models'][0]['enabled']}")
    print(f"\n  Anthropic 模型: {config['models'][1]['model']}")
    print(f"  Anthropic Base URL: {config['models'][1]['base_url']}")
    print(f"  Anthropic 已启用: {config['models'][1]['enabled']}")

    # 保存配置
    if save_config(config):
        print("\n✓ 配置文件保存成功")
    else:
        print("\n✗ 配置文件保存失败")
        return False

    # 重新加载配置验证
    loaded_config = load_config()
    if loaded_config['models'][0]['model'] == config['models'][0]['model']:
        print("✓ 配置文件加载验证成功")
        return True
    else:
        print("✗ 配置文件加载验证失败")
        return False


def test_openai_api():
    """测试 OpenAI API"""
    print("\n" + "=" * 60)
    print("测试 2: OpenAI API (glm-4.7)")
    print("=" * 60)

    config = load_config()
    test_text = "Hello, how are you?"

    print(f"\n测试文本: {test_text}")
    print("正在调用 API...\n")

    try:
        result_parts = []
        for chunk in translate_stream_with_fallback(test_text, config):
            print(chunk, end='', flush=True)
            result_parts.append(chunk)

        print("\n")
        full_result = ''.join(result_parts)

        if full_result:
            print("✓ OpenAI API 调用成功")
            return True
        else:
            print("✗ OpenAI API 返回空结果")
            return False

    except Exception as e:
        print(f"\n✗ OpenAI API 调用失败: {e}")
        return False


def test_anthropic_api():
    """测试 Anthropic API"""
    print("\n" + "=" * 60)
    print("测试 3: Anthropic API (ark-code-latest)")
    print("=" * 60)

    config = load_config()

    # 临时禁用 OpenAI，只测试 Anthropic
    config['models'][0]['enabled'] = False
    config['models'][1]['enabled'] = True

    test_text = "Hello, how are you?"

    print(f"\n测试文本: {test_text}")
    print("正在调用 API...\n")

    try:
        result_parts = []
        for chunk in translate_stream_with_fallback(test_text, config):
            print(chunk, end='', flush=True)
            result_parts.append(chunk)

        print("\n")
        full_result = ''.join(result_parts)

        if full_result:
            print("✓ Anthropic API 调用成功")
            return True
        else:
            print("✗ Anthropic API 返回空结果")
            return False

    except Exception as e:
        print(f"\n✗ Anthropic API 调用失败: {e}")
        return False


def test_fallback():
    """测试 Fallback 机制"""
    print("\n" + "=" * 60)
    print("测试 4: Fallback 机制")
    print("=" * 60)

    config = load_config()

    # 两个模型都启用
    config['models'][0]['enabled'] = True
    config['models'][1]['enabled'] = True

    test_text = "Good morning"

    print(f"\n测试文本: {test_text}")
    print("正在测试 Fallback 机制（优先使用第一个可用模型）...\n")

    try:
        result_parts = []
        for chunk in translate_stream_with_fallback(test_text, config):
            print(chunk, end='', flush=True)
            result_parts.append(chunk)

        print("\n")
        full_result = ''.join(result_parts)

        if full_result:
            print("✓ Fallback 机制正常工作")
            return True
        else:
            print("✗ Fallback 返回空结果")
            return False

    except Exception as e:
        print(f"\n✗ Fallback 测试失败: {e}")
        return False


def main():
    """主测试函数"""
    print("\n" + "=" * 60)
    print("AI 翻译助手 - API 配置测试")
    print("=" * 60)

    results = {
        "配置文件": False,
        "OpenAI API": False,
        "Anthropic API": False,
        "Fallback 机制": False
    }

    # 测试配置
    results["配置文件"] = test_config()

    # 测试 OpenAI API
    results["OpenAI API"] = test_openai_api()

    # 测试 Anthropic API
    results["Anthropic API"] = test_anthropic_api()

    # 测试 Fallback
    results["Fallback 机制"] = test_fallback()

    # 总结
    print("\n" + "=" * 60)
    print("测试结果汇总")
    print("=" * 60)

    for test_name, passed in results.items():
        status = "✓ 通过" if passed else "✗ 失败"
        print(f"{test_name:20s}: {status}")

    all_passed = all(results.values())
    print("\n" + "=" * 60)
    if all_passed:
        print("🎉 所有测试通过！")
    else:
        print("⚠️  部分测试失败，请检查配置和网络连接")
    print("=" * 60)

    return 0 if all_passed else 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
