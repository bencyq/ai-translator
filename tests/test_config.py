"""
配置模块单元测试 - 阶段2

测试内容:
- 阶段2.1: 配置文件路径管理
- 阶段2.2: 默认配置生成
- 阶段2.3: 配置加载功能
- 阶段2.4: 配置保存功能

运行方式: pytest tests/test_config.py -v
"""

import json
import pytest
from pathlib import Path
from src.config import (
    get_config_dir,
    get_config_path,
    get_log_path,
    get_default_config,
    load_config,
    save_config
)


def test_get_config_dir():
    """阶段2.1: 测试配置目录创建"""
    config_dir = get_config_dir()
    assert config_dir.exists()
    assert config_dir.is_dir()
    assert str(config_dir).endswith(".config/ai-translator")


def test_get_config_path():
    """阶段2.1: 测试配置文件路径"""
    config_path = get_config_path()
    assert str(config_path).endswith("config.json")


def test_get_log_path():
    """阶段2.1: 测试日志文件路径"""
    log_path = get_log_path()
    assert str(log_path).endswith("app.log")


def test_get_default_config():
    """阶段2.2: 测试默认配置结构"""
    config = get_default_config()

    # 检查必需字段
    assert "log_level" in config
    assert "history_size" in config
    assert "double_press_interval" in config
    assert "models" in config
    assert "fallback_enabled" in config
    assert "fallback_retries" in config
    assert "timeout" in config

    # 检查默认值
    assert config["log_level"] == "INFO"
    assert config["history_size"] == 10
    assert config["double_press_interval"] == 500
    assert config["fallback_enabled"] is True
    assert config["fallback_retries"] == 2
    assert config["timeout"] == 30

    # 检查 models 配置
    assert isinstance(config["models"], list)
    assert len(config["models"]) >= 1

    for model in config["models"]:
        assert "provider" in model
        assert "model" in model
        assert "api_key" in model
        assert "enabled" in model
        assert "priority" in model


def test_save_and_load_config(tmp_path, monkeypatch):
    """阶段2.3和2.4: 测试配置保存和加载"""
    # 使用临时目录
    test_config_dir = tmp_path / ".config" / "ai-translator"
    test_config_dir.mkdir(parents=True, exist_ok=True)

    test_config_path = test_config_dir / "config.json"

    # Mock 配置路径
    monkeypatch.setattr("src.config.get_config_path", lambda: test_config_path)

    # 创建测试配置
    test_config = get_default_config()
    test_config["log_level"] = "DEBUG"

    # 保存配置
    assert save_config(test_config) is True
    assert test_config_path.exists()

    # 加载配置
    loaded_config = load_config()
    assert loaded_config["log_level"] == "DEBUG"


def test_load_config_when_not_exists(tmp_path, monkeypatch):
    """阶段2.3: 测试配置文件不存在时返回默认配置"""
    test_config_path = tmp_path / "nonexistent_config.json"
    monkeypatch.setattr("src.config.get_config_path", lambda: test_config_path)

    config = load_config()
    default_config = get_default_config()

    assert config == default_config


def test_load_config_with_invalid_json(tmp_path, monkeypatch):
    """阶段2.3: 测试配置文件格式错误时返回默认配置"""
    test_config_path = tmp_path / "invalid_config.json"

    # 创建无效的 JSON 文件
    with open(test_config_path, 'w') as f:
        f.write("{ invalid json }")

    monkeypatch.setattr("src.config.get_config_path", lambda: test_config_path)

    config = load_config()
    default_config = get_default_config()

    assert config == default_config
