"""
AI 翻译助手 - UI 模块

实现翻译结果弹窗的创建和管理
"""

# 修复 macOS 15+ 兼容性问题 (必须在导入 tkinter 前设置)
import os
os.environ['TK_SILENCE_DEPRECATION'] = '1'

import tkinter as tk
from tkinter import scrolledtext
import logging
from typing import Tuple


def get_mouse_position() -> Tuple[int, int]:
    """
    获取当前鼠标位置

    Returns:
        Tuple[int, int]: (x, y) 鼠标坐标
    """
    try:
        from Quartz import NSEvent
        loc = NSEvent.mouseLocation()
        # macOS 坐标系原点在左下角,需要转换
        screen_height = get_screen_size()[1]
        return int(loc.x), int(screen_height - loc.y)
    except Exception as e:
        logging.error(f"获取鼠标位置失败: {e}")
        return (100, 100)  # 默认位置


def get_screen_size() -> Tuple[int, int]:
    """
    获取主屏幕尺寸

    Returns:
        Tuple[int, int]: (width, height) 屏幕尺寸
    """
    try:
        from AppKit import NSScreen
        screen = NSScreen.mainScreen()
        frame = screen.frame()
        return int(frame.size.width), int(frame.size.height)
    except Exception as e:
        logging.error(f"获取屏幕尺寸失败: {e}")
        return (1920, 1080)  # 默认尺寸


def calculate_popup_position(window_width: int = 500, window_height: int = 400) -> Tuple[int, int]:
    """
    根据鼠标位置和屏幕边界计算弹窗位置

    Args:
        window_width: 窗口宽度
        window_height: 窗口高度

    Returns:
        Tuple[int, int]: (x, y) 窗口左上角坐标
    """
    mouse_x, mouse_y = get_mouse_position()
    screen_width, screen_height = get_screen_size()

    # 计算窗口位置,默认在鼠标右下方
    x = mouse_x + 10
    y = mouse_y + 10

    # 检查右边界
    if x + window_width > screen_width:
        x = screen_width - window_width - 10

    # 检查下边界
    if y + window_height > screen_height:
        y = screen_height - window_height - 10

    # 确保不超出左边界和上边界
    x = max(10, x)
    y = max(10, y)

    return x, y


class TranslationWindow:
    """
    翻译结果弹窗类

    - 无标题栏
    - 可拖动
    - 支持流式文本显示
    - 支持复制文本
    """

    def __init__(self, width: int = 500, height: int = 400):
        """
        初始化翻译窗口

        Args:
            width: 窗口宽度
            height: 窗口高度
        """
        self.width = width
        self.height = height

        # 创建主窗口
        self.root = tk.Tk()
        self.root.title("AI 翻译")
        self.root.geometry(f"{width}x{height}")

        # 移除标题栏装饰
        self.root.overrideredirect(True)

        # 设置窗口位置
        x, y = calculate_popup_position(width, height)
        self.root.geometry(f"{width}x{height}+{x}+{y}")

        # 设置窗口样式
        self.root.configure(bg="#2b2b2b")

        # 设置窗口置顶
        self.root.attributes("-topmost", True)

        # 创建 UI 元素
        self._create_widgets()

        # 绑定拖动事件
        self._bind_drag_events()

        logging.info(f"翻译窗口已创建: {width}x{height} at ({x}, {y})")

    def _create_widgets(self):
        """创建窗口内的 UI 元素"""
        # 顶部工具栏
        toolbar = tk.Frame(self.root, bg="#1e1e1e", height=30)
        toolbar.pack(side=tk.TOP, fill=tk.X)

        # 标题标签
        title_label = tk.Label(
            toolbar,
            text="AI 翻译结果",
            bg="#1e1e1e",
            fg="#ffffff",
            font=("Arial", 12)
        )
        title_label.pack(side=tk.LEFT, padx=10)

        # 复制按钮
        copy_button = tk.Button(
            toolbar,
            text="复制",
            bg="#3c3c3c",
            fg="#ffffff",
            relief=tk.FLAT,
            command=self.copy_text,
            padx=10
        )
        copy_button.pack(side=tk.RIGHT, padx=5, pady=5)

        # 关闭按钮
        close_button = tk.Button(
            toolbar,
            text="✕",
            bg="#3c3c3c",
            fg="#ffffff",
            relief=tk.FLAT,
            command=self.close,
            padx=10
        )
        close_button.pack(side=tk.RIGHT, padx=5, pady=5)

        # 文本显示区域
        self.text_area = scrolledtext.ScrolledText(
            self.root,
            wrap=tk.WORD,
            bg="#2b2b2b",
            fg="#ffffff",
            font=("Arial", 13),
            insertbackground="#ffffff",
            relief=tk.FLAT,
            padx=15,
            pady=15
        )
        self.text_area.pack(side=tk.TOP, fill=tk.BOTH, expand=True)

    def _bind_drag_events(self):
        """绑定窗口拖动事件"""
        self._drag_start_x = 0
        self._drag_start_y = 0

        def start_drag(event):
            self._drag_start_x = event.x
            self._drag_start_y = event.y

        def do_drag(event):
            x = self.root.winfo_x() + event.x - self._drag_start_x
            y = self.root.winfo_y() + event.y - self._drag_start_y
            self.root.geometry(f"+{x}+{y}")

        # 绑定到窗口和标题栏
        self.root.bind("<Button-1>", start_drag)
        self.root.bind("<B1-Motion>", do_drag)

    def set_text(self, text: str):
        """
        设置显示的文本

        Args:
            text: 要显示的文本
        """
        self.text_area.delete(1.0, tk.END)
        self.text_area.insert(tk.END, text)
        self.text_area.see(tk.END)
        logging.debug(f"设置文本: {len(text)} 字符")

    def append_text(self, text: str):
        """
        追加文本 (用于流式显示)

        Args:
            text: 要追加的文本
        """
        self.text_area.insert(tk.END, text)
        self.text_area.see(tk.END)
        self.root.update()  # 立即更新显示

    def copy_text(self):
        """复制文本到剪贴板"""
        text = self.text_area.get(1.0, tk.END).strip()
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        logging.info("文本已复制到剪贴板")

    def close(self):
        """关闭窗口"""
        logging.info("关闭翻译窗口")
        self.root.destroy()

    def run(self):
        """运行窗口主循环"""
        self.root.mainloop()

    def run_with_stream(self, pipe_path: str):
        """
        运行窗口并从管道流式读取文本

        Args:
            pipe_path: 命名管道路径
        """
        import threading

        def read_from_pipe():
            """从管道读取并更新文本"""
            try:
                with open(pipe_path, 'r', encoding='utf-8') as pipe:
                    while True:
                        chunk = pipe.read(1)  # 逐字符读取
                        if not chunk:
                            break
                        # 在主线程中更新 UI
                        self.root.after(0, lambda c=chunk: self.append_text(c))
                logging.info("管道读取完成")
            except Exception as e:
                logging.error(f"管道读取失败: {e}")
                self.root.after(0, lambda: self.append_text(f"\n\n❌ 读取失败: {e}"))

        # 启动后台线程读取管道
        thread = threading.Thread(target=read_from_pipe, daemon=True)
        thread.start()

        # 运行主循环
        self.root.mainloop()

        # 清理管道文件
        try:
            import os
            if os.path.exists(pipe_path):
                os.remove(pipe_path)
        except:
            pass


if __name__ == "__main__":
    # 测试 UI 模块
    logging.basicConfig(level=logging.DEBUG)

    print("测试鼠标位置获取:")
    mouse_x, mouse_y = get_mouse_position()
    print(f"鼠标位置: ({mouse_x}, {mouse_y})")

    print("\n测试屏幕尺寸获取:")
    screen_width, screen_height = get_screen_size()
    print(f"屏幕尺寸: {screen_width}x{screen_height}")

    print("\n测试弹窗位置计算:")
    popup_x, popup_y = calculate_popup_position()
    print(f"弹窗位置: ({popup_x}, {popup_y})")

    print("\n创建测试窗口 (5秒后自动关闭)...")
    window = TranslationWindow()
    window.set_text("这是一个测试窗口\n\n测试流式文本显示:")

    # 模拟流式文本
    def stream_text():
        import time
        words = ["Hello", " ", "World", "!", "\n", "这是", "流式", "文本", "显示", "测试"]
        for word in words:
            window.append_text(word)
            time.sleep(0.2)

    # 在后台线程中模拟流式显示
    import threading
    thread = threading.Thread(target=stream_text)
    thread.daemon = True
    thread.start()

    # 5秒后关闭
    window.root.after(5000, window.close)

    window.run()
