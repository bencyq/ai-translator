#!/usr/bin/env python3
"""
测试流式窗口显示
"""
import os
os.environ['TK_SILENCE_DEPRECATION'] = '1'

import sys
import time
import tempfile
import subprocess
import threading

# 添加项目路径
project_root = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_root)

def test_stream_display():
    """测试流式显示"""
    print("测试流式窗口显示...")

    # 1. 创建命名管道
    pipe_path = tempfile.mktemp(suffix='.pipe')
    try:
        os.mkfifo(pipe_path)
        print(f"✓ 创建管道: {pipe_path}")
    except Exception as e:
        print(f"✗ 创建管道失败: {e}")
        return

    # 2. 启动窗口进程
    display_script = f'''
import os
os.environ["TK_SILENCE_DEPRECATION"] = "1"

import sys
sys.path.insert(0, r"{project_root}")

from src.ui import TranslationWindow

window = TranslationWindow()
window.set_text("🔄 翻译中...\\n\\n")
window.run_with_stream(r"{pipe_path}")
'''

    print("✓ 启动窗口进程...")
    subprocess.Popen(
        [sys.executable, '-c', display_script],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        stdin=subprocess.DEVNULL
    )

    # 3. 模拟流式写入
    def write_stream():
        time.sleep(1)  # 等待窗口启动
        print("✓ 开始写入流式数据...")

        test_text = """这是流式显示测试

第一段内容...
第二段内容...
第三段内容...

✅ 流式显示完成!"""

        try:
            with open(pipe_path, 'w', encoding='utf-8') as pipe:
                for i, char in enumerate(test_text):
                    pipe.write(char)
                    pipe.flush()
                    time.sleep(0.05)  # 模拟 API 延迟

                    if (i + 1) % 20 == 0:
                        print(f"  已写入 {i + 1} 字符...")

            print(f"✓ 写入完成: {len(test_text)} 字符")
        except Exception as e:
            print(f"✗ 写入失败: {e}")

    # 启动写入线程
    thread = threading.Thread(target=write_stream, daemon=True)
    thread.start()

    print("\n窗口已启动,观察流式显示效果")
    print("(窗口会实时显示接收到的文本)")

if __name__ == "__main__":
    test_stream_display()
