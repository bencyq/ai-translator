"""
AI 翻译助手 - 主应用模块

包含日志系统、权限检查、快捷键监听、菜单栏应用等功能
"""

import logging
import logging.handlers
import os
from pathlib import Path

from .config import get_config_dir


def setup_logging(log_level: str = "INFO") -> None:
    """
    配置日志系统

    - 日志文件: ~/.config/ai-translator/app.log
    - 文件大小限制: 5MB
    - 备份数量: 3个
    - 同时输出到文件和控制台

    Args:
        log_level: 日志级别 (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    """
    # 获取日志文件路径
    log_dir = get_config_dir()
    log_file = os.path.join(log_dir, "app.log")

    # 创建 logger
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, log_level.upper(), logging.INFO))

    # 清除现有的 handlers
    logger.handlers.clear()

    # 日志格式
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )

    # 1. 文件 handler (rotating, 5MB, 保留3个备份)
    file_handler = logging.handlers.RotatingFileHandler(
        log_file,
        maxBytes=5 * 1024 * 1024,  # 5MB
        backupCount=3,
        encoding='utf-8'
    )
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    # 2. 控制台 handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    logging.info("日志系统已初始化")
    logging.info(f"日志文件: {log_file}")


def check_accessibility_permission() -> bool:
    """
    检查辅助功能权限

    Returns:
        bool: True 表示已授权, False 表示未授权
    """
    try:
        from Quartz import CGWindowListCopyWindowInfo, kCGWindowListOptionAll, kCGNullWindowID
        # 尝试获取窗口列表,如果没有权限会返回空列表或报错
        windows = CGWindowListCopyWindowInfo(kCGWindowListOptionAll, kCGNullWindowID)
        logging.info("辅助功能权限检查: 已授权")
        return True
    except Exception as e:
        logging.warning(f"辅助功能权限检查: 未授权 - {e}")
        return False


def open_accessibility_settings() -> None:
    """
    打开系统设置的辅助功能页面
    """
    import subprocess
    try:
        # macOS Ventura 及以后版本
        subprocess.run([
            "open",
            "x-apple.systempreferences:com.apple.preference.security?Privacy_Accessibility"
        ])
        logging.info("已打开辅助功能设置页面")
    except Exception as e:
        logging.error(f"打开辅助功能设置失败: {e}")


def get_selected_text() -> str:
    """
    从剪贴板获取文本

    由于快捷键是 Cmd+C+C，第一次 Cmd+C 已经将选中文本复制到剪贴板
    因此直接从剪贴板读取即可

    Returns:
        str: 剪贴板中的文本,如果获取失败返回空字符串
    """
    import subprocess

    applescript = '''
    try
        set theText to the clipboard as text
        return theText
    on error
        return ""
    end try
    '''

    try:
        result = subprocess.run(
            ["osascript", "-e", applescript],
            capture_output=True,
            text=True,
            timeout=2
        )

        if result.returncode == 0:
            text = result.stdout.strip()
            if text:
                logging.info(f"从剪贴板获取文本成功: {len(text)} 字符")
            else:
                logging.warning("剪贴板为空")
            return text
        else:
            logging.error(f"获取剪贴板内容失败: {result.stderr}")
            return ""

    except Exception as e:
        logging.error(f"获取剪贴板内容异常: {e}")
        return ""


class HotkeyListener:
    """
    快捷键监听器类

    监听 Cmd+C+C 组合键 (两次 Cmd+C,间隔时间可配置)
    """

    def __init__(self, callback, interval_ms: int = 500):
        """
        初始化快捷键监听器

        Args:
            callback: 检测到快捷键时的回调函数
            interval_ms: 两次 Cmd+C 的最大间隔时间 (毫秒)
        """
        from pynput import keyboard
        import time

        self.callback = callback
        self.interval = interval_ms / 1000.0  # 转换为秒
        self.last_cmd_c_time = 0
        self.cmd_pressed = False

        logging.info(f"快捷键监听器已初始化: Cmd+C+C (间隔 {interval_ms}ms)")

        def on_press(key):
            """按键按下事件"""
            # 检测 Cmd 键 (macOS 上的 Command 键)
            if key in (keyboard.Key.cmd, keyboard.Key.cmd_l, keyboard.Key.cmd_r):
                self.cmd_pressed = True

        def on_release(key):
            """按键释放事件"""
            import time

            # 检测 Cmd 键释放
            if key in (keyboard.Key.cmd, keyboard.Key.cmd_l, keyboard.Key.cmd_r):
                self.cmd_pressed = False

            # 检测 C 键释放 (且 Cmd 正在按下)
            if self.cmd_pressed and hasattr(key, 'char') and key.char == 'c':
                current_time = time.time()

                # 检查是否在时间间隔内
                if current_time - self.last_cmd_c_time <= self.interval:
                    logging.info("检测到 Cmd+C+C 快捷键")
                    # 触发回调
                    try:
                        self.callback()
                    except Exception as e:
                        logging.error(f"快捷键回调执行失败: {e}")

                    # 重置时间
                    self.last_cmd_c_time = 0
                else:
                    # 记录第一次 Cmd+C
                    self.last_cmd_c_time = current_time

        # 创建监听器
        self.listener = keyboard.Listener(
            on_press=on_press,
            on_release=on_release
        )

    def start(self):
        """启动监听器"""
        self.listener.start()
        logging.info("快捷键监听器已启动")

    def stop(self):
        """停止监听器"""
        self.listener.stop()
        logging.info("快捷键监听器已停止")

    def join(self):
        """等待监听器结束"""
        self.listener.join()


class AITranslatorApp:
    """
    AI 翻译助手菜单栏应用

    集成配置加载、历史记录、快捷键监听、翻译功能
    """

    def __init__(self):
        """初始化菜单栏应用"""
        import rumps
        from .config import load_config
        from .history import HistoryManager

        # 加载配置
        self.config = load_config()
        logging.info("配置已加载")

        # 初始化历史记录
        history_size = self.config.get("history_size", 10)
        self.history = HistoryManager(max_size=history_size)
        logging.info(f"历史记录管理器已初始化: max_size={history_size}")

        # 初始化快捷键监听器
        interval_ms = self.config.get("double_press_interval", 500)
        self.hotkey_listener = HotkeyListener(
            callback=self.on_hotkey_triggered,
            interval_ms=interval_ms
        )

        # 创建菜单栏应用
        self.app = rumps.App("AI 翻译", "🌐")

        # 创建菜单项
        self.app.menu = [
            rumps.MenuItem("关于", callback=self.show_about),
            rumps.separator,
            rumps.MenuItem("检查权限", callback=self.check_permission),
            rumps.MenuItem("打开配置", callback=self.open_config),
            rumps.MenuItem("查看历史", callback=self.show_history),
            rumps.separator,
            rumps.MenuItem("退出", callback=self.quit_app)
        ]

        # 启动快捷键监听
        self.hotkey_listener.start()

        logging.info("菜单栏应用已初始化")

    def show_about(self, _):
        """显示关于信息"""
        import rumps
        rumps.alert(
            title="AI 翻译助手",
            message="版本: 1.0.0\n\n使用 Cmd+C+C 快捷键翻译选中文本",
            ok="确定"
        )

    def check_permission(self, _):
        """检查并提示权限"""
        import rumps

        # rumps 回调函数本身在主线程,直接执行即可
        has_permission = check_accessibility_permission()

        if has_permission:
            rumps.alert(
                title="权限检查",
                message="✅ 辅助功能权限已授权",
                ok="确定"
            )
        else:
            response = rumps.alert(
                title="权限检查",
                message="❌ 未授予辅助功能权限\n\n需要授权才能获取选中文本",
                ok="打开设置",
                cancel="取消"
            )
            if response == 1:  # 点击了"打开设置"
                open_accessibility_settings()

    def open_config(self, _):
        """打开配置文件"""
        import subprocess
        from .config import get_config_path

        config_path = get_config_path()
        subprocess.run(["open", config_path])
        logging.info(f"打开配置文件: {config_path}")

    def show_history(self, _):
        """显示历史记录"""
        import rumps

        records = self.history.get_all()

        if not records:
            rumps.alert(
                title="历史记录",
                message="暂无历史记录",
                ok="确定"
            )
            return

        # 格式化历史记录
        history_text = "\n\n".join([
            f"{i+1}. {record['original'][:30]}...\n   → {record['translated'][:30]}..."
            for i, record in enumerate(records[:5])  # 只显示最近5条
        ])

        rumps.alert(
            title=f"历史记录 ({len(records)} 条)",
            message=history_text,
            ok="确定"
        )

    def on_hotkey_triggered(self):
        """
        快捷键触发时的回调函数

        执行完整的翻译流程:
        1. 获取选中文本
        2. 调用翻译 API
        3. 显示翻译结果
        4. 保存到历史记录
        """
        import threading

        logging.info("快捷键触发,开始翻译流程")

        # 在后台线程中执行翻译 (避免阻塞快捷键监听)
        thread = threading.Thread(target=self._translate_workflow)
        thread.daemon = True
        thread.start()

    def _translate_workflow(self):
        """翻译工作流程 (在独立进程中显示窗口,使用命名管道实现流式显示)"""
        from .translator import translate_stream_with_fallback
        import subprocess
        import sys
        import tempfile
        import os

        try:
            # 1. 获取选中文本
            text = get_selected_text()

            if not text:
                logging.warning("未获取到选中文本")
                return

            logging.info(f"开始翻译: {text[:50]}...")

            # 2. 创建命名管道
            pipe_path = tempfile.mktemp(suffix='.pipe')
            try:
                os.mkfifo(pipe_path)
                logging.info(f"创建命名管道: {pipe_path}")
            except Exception as e:
                logging.error(f"创建管道失败: {e}")
                return

            # 3. 获取项目根目录
            project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

            # 4. 启动窗口进程 (先启动,显示"翻译中...")
            display_script = f'''
import os
os.environ["TK_SILENCE_DEPRECATION"] = "1"

import sys
sys.path.insert(0, r"{project_root}")

from src.ui import TranslationWindow

# 创建窗口
window = TranslationWindow()
window.set_text("🔄 翻译中...\\n\\n")

# 流式读取管道内容
window.run_with_stream(r"{pipe_path}")
'''

            subprocess.Popen(
                [sys.executable, '-c', display_script],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                stdin=subprocess.DEVNULL
            )

            logging.info("翻译窗口已启动")

            # 5. 调用翻译 API 并写入管道
            translated_text = ""

            try:
                # 打开管道进行写入 (会阻塞直到读取端打开)
                with open(pipe_path, 'w', encoding='utf-8') as pipe:
                    for chunk in translate_stream_with_fallback(text, self.config):
                        translated_text += chunk
                        pipe.write(chunk)
                        pipe.flush()  # 立即刷新

                logging.info(f"翻译完成: {len(translated_text)} 字符")

                # 6. 保存到历史记录
                self.history.add_record(text, translated_text)

            except Exception as e:
                error_msg = f"翻译失败: {str(e)}"
                logging.error(error_msg)

                # 写入错误信息到管道
                try:
                    with open(pipe_path, 'w', encoding='utf-8') as pipe:
                        pipe.write(f"❌ {error_msg}")
                except:
                    pass

        except Exception as e:
            logging.error(f"翻译工作流程异常: {e}")

    def quit_app(self, _):
        """退出应用"""
        logging.info("应用退出")

        # 停止快捷键监听
        self.hotkey_listener.stop()

        import rumps
        rumps.quit_application()

    def run(self):
        """运行应用"""
        logging.info("启动菜单栏应用")

        # 检查权限
        if not check_accessibility_permission():
            logging.warning("未授予辅助功能权限")

        self.app.run()


def main():
    """
    主入口函数

    1. 初始化日志系统
    2. 检查权限
    3. 启动菜单栏应用
    """
    from .config import load_config

    # 加载配置
    config = load_config()

    # 初始化日志系统
    log_level = config.get("log_level", "INFO")
    setup_logging(log_level)

    logging.info("=" * 50)
    logging.info("AI 翻译助手启动")
    logging.info("=" * 50)

    # 创建并运行应用
    app = AITranslatorApp()
    app.run()


if __name__ == "__main__":
    main()
