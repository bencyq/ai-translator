"""
配置管理模块
负责加载、保存和管理应用配置
"""
import json
from pathlib import Path
from typing import Dict, Any


def get_config_dir() -> Path:
    """
    获取配置目录路径，如果不存在则创建

    Returns:
        Path: 配置目录路径 (~/.config/ai-translator)
    """
    config_dir = Path.home() / ".config" / "ai-translator"
    config_dir.mkdir(parents=True, exist_ok=True)
    return config_dir


def get_config_path() -> Path:
    """
    获取配置文件完整路径

    Returns:
        Path: 配置文件路径
    """
    return get_config_dir() / "config.json"


def get_log_path() -> Path:
    """
    获取日志文件完整路径

    Returns:
        Path: 日志文件路径
    """
    return get_config_dir() / "app.log"


def get_default_config() -> Dict[str, Any]:
    """
    获取默认配置

    Returns:
        Dict: 默认配置字典
    """
    return {
        "log_level": "INFO",
        "history_size": 10,
        "double_press_interval": 500,
        "models": [
            {
                "provider": "openai",
                "model": "glm-4.7",
                "api_key": "ddc9b5bc-3d91-44b8-b38c-2fbeb56896de",
                "base_url": "https://ark.cn-beijing.volces.com/api/coding/v3",
                "enabled": True,
                "priority": 1
            },
            {
                "provider": "anthropic",
                "model": "ark-code-latest",
                "api_key": "ddc9b5bc-3d91-44b8-b38c-2fbeb56896de",
                "base_url": "https://ark.cn-beijing.volces.com/api/coding",
                "enabled": True,
                "priority": 2
            }
        ],
        "fallback_enabled": True,
        "fallback_retries": 2,
        "timeout": 30
    }


def load_config() -> Dict[str, Any]:
    """
    加载配置文件，如果不存在则返回默认配置

    Returns:
        Dict: 配置字典
    """
    config_path = get_config_path()

    if not config_path.exists():
        return get_default_config()

    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError) as e:
        print(f"加载配置文件失败: {e}")
        print("使用默认配置")
        return get_default_config()


def save_config(config: Dict[str, Any]) -> bool:
    """
    保存配置到文件

    Args:
        config: 配置字典

    Returns:
        bool: 是否保存成功
    """
    config_path = get_config_path()

    try:
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        return True
    except IOError as e:
        print(f"保存配置文件失败: {e}")
        return False


if __name__ == "__main__":
    # 测试代码
    print("配置目录:", get_config_dir())
    print("配置文件路径:", get_config_path())
    print("日志文件路径:", get_log_path())
    print("\n默认配置:")
    print(json.dumps(get_default_config(), indent=2, ensure_ascii=False))

    # 测试保存和加载
    print("\n测试保存配置...")
    test_config = get_default_config()
    if save_config(test_config):
        print("保存成功")
        print("\n测试加载配置...")
        loaded_config = load_config()
        print("加载成功")
        print(json.dumps(loaded_config, indent=2, ensure_ascii=False))
