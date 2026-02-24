"""
AI 翻译助手 - py2app 打包配置

使用方法:
1. 开发模式: python setup.py py2app -A
2. 发布模式: python setup.py py2app
"""

from setuptools import setup

APP = ['src/app.py']
DATA_FILES = []

OPTIONS = {
    'argv_emulation': False,  # 不模拟命令行参数
    'iconfile': None,  # 可以指定应用图标
    'plist': {
        'CFBundleName': 'AI Translator',
        'CFBundleDisplayName': 'AI 翻译助手',
        'CFBundleGetInfoString': "AI 翻译助手 - 使用 Cmd+C+C 快捷键翻译选中文本",
        'CFBundleIdentifier': 'com.aitranslator.app',
        'CFBundleVersion': "1.0.0",
        'CFBundleShortVersionString': "1.0.0",
        'LSUIElement': True,  # 后台运行,不显示在 Dock 中
        'NSAppleEventsUsageDescription': '需要获取选中文本以进行翻译',
        'NSAppleScriptEnabled': True,
    },
    'packages': [
        'rumps',
        'pynput',
        'openai',
        'anthropic',
        'tkinter',
        'Quartz',
        'AppKit',
    ],
    'includes': [
        'src.config',
        'src.history',
        'src.translator',
        'src.ui',
    ],
}

setup(
    name='AI Translator',
    app=APP,
    data_files=DATA_FILES,
    options={'py2app': OPTIONS},
    setup_requires=['py2app'],
)
