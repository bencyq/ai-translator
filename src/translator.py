"""
翻译逻辑模块
包含文本检测、提示词生成、API 调用和 fallback 机制
"""
import re
import logging
from typing import Dict, Any, Generator, List
from openai import OpenAI
from anthropic import Anthropic

logger = logging.getLogger(__name__)


def is_single_word(text: str) -> bool:
    """
    判断文本是否为单个英文单词

    Args:
        text: 待检测文本

    Returns:
        bool: 是否为单个英文单词
    """
    text = text.strip()

    if not text:
        return False

    pattern = r"^[a-zA-Z]+(?:[-'][a-zA-Z]+)*$"
    return bool(re.match(pattern, text))


def get_system_prompt(text: str) -> str:
    """
    根据文本类型生成系统提示词

    Args:
        text: 待翻译文本

    Returns:
        str: 系统提示词
    """
    base_prompt = """你是一个专业的翻译助手。
请将用户提供的文本翻译成中文。
要求：
1. 准确传达原文意思
2. 使用地道的中文表达
3. 保持原文的语气和风格
4. 直接输出翻译结果，不要添加任何解释"""

    if is_single_word(text):
        return """你是一个专业的英语词汇助手。
请对用户提供的英文单词进行详细解释，包括：
1. 中文释义
2. 词性
3. 常用搭配或例句
4. 如果有多个常用含义，请列出

格式示例：
单词: example
词性: n. (名词)
释义: 例子；榜样
常用搭配:
- for example 例如
- set an example 树立榜样
例句: This is a good example of teamwork. （这是团队合作的好例子）"""

    return base_prompt


def translate_with_openai_stream(
    text: str,
    api_key: str,
    model: str = "gpt-4o",
    timeout: int = 30,
    base_url: str = None
) -> Generator[str, None, None]:
    """
    使用 OpenAI API 进行流式翻译

    Args:
        text: 待翻译文本
        api_key: OpenAI API Key
        model: 模型名称
        timeout: 超时时间（秒）
        base_url: 自定义 API 基础 URL（可选）

    Yields:
        str: 翻译结果的文本片段

    Raises:
        Exception: API 调用失败
    """
    try:
        client_kwargs = {"api_key": api_key, "timeout": timeout}
        if base_url:
            client_kwargs["base_url"] = base_url
        client = OpenAI(**client_kwargs)

        system_prompt = get_system_prompt(text)

        stream = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": text}
            ],
            stream=True,
            temperature=0.3
        )

        for chunk in stream:
            if chunk.choices[0].delta.content is not None:
                yield chunk.choices[0].delta.content

    except Exception as e:
        logger.error(f"OpenAI API 调用失败: {e}")
        raise


def translate_with_anthropic_stream(
    text: str,
    api_key: str,
    model: str = "claude-3-5-sonnet-20241022",
    timeout: int = 30,
    base_url: str = None
) -> Generator[str, None, None]:
    """
    使用 Anthropic API 进行流式翻译

    Args:
        text: 待翻译文本
        api_key: Anthropic API Key
        model: 模型名称
        timeout: 超时时间（秒）
        base_url: 自定义 API 基础 URL（可选）

    Yields:
        str: 翻译结果的文本片段

    Raises:
        Exception: API 调用失败
    """
    try:
        client_kwargs = {"api_key": api_key, "timeout": timeout}
        if base_url:
            client_kwargs["base_url"] = base_url
        client = Anthropic(**client_kwargs)

        system_prompt = get_system_prompt(text)

        with client.messages.stream(
            model=model,
            max_tokens=1024,
            temperature=0.3,
            system=system_prompt,
            messages=[
                {"role": "user", "content": text}
            ]
        ) as stream:
            for text_chunk in stream.text_stream:
                yield text_chunk

    except Exception as e:
        logger.error(f"Anthropic API 调用失败: {e}")
        raise


def get_available_models(config: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    获取可用的模型列表（已启用且按优先级排序）

    Args:
        config: 配置字典

    Returns:
        List[Dict]: 可用模型列表，按优先级从高到低排序
    """
    models = config.get("models", [])
    enabled_models = [m for m in models if m.get("enabled", False)]
    enabled_models.sort(key=lambda m: m.get("priority", 999))
    return enabled_models


def translate_stream_with_fallback(
    text: str,
    config: Dict[str, Any]
) -> Generator[str, None, None]:
    """
    带 fallback 机制的流式翻译

    Args:
        text: 待翻译文本
        config: 配置字典

    Yields:
        str: 翻译结果的文本片段

    Raises:
        Exception: 所有模型都失败时抛出异常
    """
    available_models = get_available_models(config)

    if not available_models:
        raise Exception("没有可用的翻译模型，请检查配置")

    fallback_enabled = config.get("fallback_enabled", True)
    max_retries = config.get("fallback_retries", 2) if fallback_enabled else 0
    timeout = config.get("timeout", 30)

    last_error = None
    models_to_try = available_models[:max_retries + 1]

    for model_config in models_to_try:
        provider = model_config.get("provider")
        model = model_config.get("model")
        api_key = model_config.get("api_key")
        base_url = model_config.get("base_url")

        if not api_key:
            logger.warning(f"模型 {provider}/{model} 没有配置 API Key，跳过")
            continue

        try:
            logger.info(f"尝试使用模型: {provider}/{model}")

            if provider == "openai":
                yield from translate_with_openai_stream(text, api_key, model, timeout, base_url)
                return

            if provider == "anthropic":
                yield from translate_with_anthropic_stream(text, api_key, model, timeout, base_url)
                return

            logger.warning(f"不支持的提供商: {provider}")

        except Exception as e:
            last_error = e
            logger.error(f"模型 {provider}/{model} 调用失败: {e}")

            if not fallback_enabled or model_config == models_to_try[-1]:
                break

            logger.info("尝试下一个模型...")

    error_msg = f"所有翻译模型都失败了。最后的错误: {last_error}"
    logger.error(error_msg)
    raise Exception(error_msg)


if __name__ == "__main__":
    # 测试代码
    print("测试单词检测:")
    test_cases = [
        ("Hello", True),
        ("hello", True),
        ("e-mail", True),
        ("don't", True),
        ("Hello World", False),
        ("你好", False),
        ("Hello123", False),
        ("", False),
        ("   test   ", True),
    ]

    for text, expected in test_cases:
        result = is_single_word(text)
        status = "✓" if result == expected else "✗"
        print(f"{status} '{text}' -> {result} (期望: {expected})")

    print("\n测试提示词生成:")
    print("单词提示词:")
    print(get_system_prompt("hello"))
    print("\n普通文本提示词:")
    print(get_system_prompt("Hello World"))
