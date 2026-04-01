import time
import sys
import json
try:
    import cv2
    import dxcam
    import win32api
    import win32con
    import win32gui
    import uiautomation as auto
    from mcp.server.fastmcp import FastMCP, Image
except ImportError as e:
    print(f"Missing dependency: {e}", file=sys.stderr)
    sys.exit(1)

mcp = FastMCP("System Perception DXGI Silent v3.0")
camera = dxcam.create(output_color="BGR")

def _get_window_from_point(x, y):
    hwnd = win32gui.WindowFromPoint((x, y))
    child_hwnd = hwnd
    while True:
        try:
            cx, cy = win32gui.ScreenToClient(child_hwnd, (x, y))
            next_hwnd = win32gui.ChildWindowFromPointEx(child_hwnd, (cx, cy), win32con.CWP_SKIPINVISIBLE)
            if not next_hwnd or next_hwnd == child_hwnd:
                break
            child_hwnd = next_hwnd
        except:
            break
    return child_hwnd

@mcp.tool()
def get_gpu_frame() -> Image:
    """获取当前屏幕的极速快照。直接从 GPU 显存 (DXGI) 读取，延迟极低。"""
    frame = camera.grab()
    retries = 5
    while frame is None and retries > 0:
        time.sleep(0.05)
        frame = camera.grab()
        retries -= 1
        
    if frame is None:
        raise RuntimeError("无法从 GPU 抓取屏幕帧。请确保屏幕未锁定且有画面更新。")
        
    success, buffer = cv2.imencode('.jpg', frame, [int(cv2.IMWRITE_JPEG_QUALITY), 65])
    if not success:
        raise RuntimeError("图像压缩失败。")
        
    return Image(data=buffer.tobytes(), format="image/jpeg")

@mcp.tool()
def get_ui_tree() -> str:
    """
    终极优化：在不截图的情况下，瞬间返回当前屏幕上所有重要窗口及控件的树状文本结构（JSON）。
    速度极快，用于直接查找按钮、输入框、桌面图标的名字和精确坐标，以代替肉眼识别。
    """
    root = auto.GetRootControl()
    result = []
    # 仅遍历前几层活动窗口，防止树太大撑爆 Token
    for window in root.GetChildren():
        if not window.IsOffscreen:
            rect = window.BoundingRectangle
            win_info = {
                "name": window.Name,
                "type": window.ControlTypeName,
                "bbox": [rect.left, rect.top, rect.right, rect.bottom]
            }
            result.append(win_info)
    return json.dumps(result, ensure_ascii=False)

@mcp.tool()
def invoke_ui_element(name: str, action: str = 'invoke') -> str:
    """
    终极优化：直接通过底层 UI 树结构寻找指定名称的元素（如 'Microsoft Edge' 图标或某个按钮），并触发它。
    完全绕过视觉截图和坐标计算大模型推理，响应时间从数秒缩短到百毫秒级。
    action 可选: 'invoke' (调用默认), 'click' (单机), 'double_click' (双击)。
    """
    element = auto.Control(Name=name)
    if element.Exists(2, 0): # Timeout 2s
        try:
            if action == 'double_click':
                element.DoubleClick()
            elif action == 'click':
                element.Click()
            else:
                # 'invoke' 适用于大多按钮，如果不支持 invoke 则 fallback 到 click
                try: element.Invoke()
                except: element.Click()
            return f"Successfully {action}ed element: {name}"
        except Exception as e:
            return f"Found element '{name}', but failed to {action}: {e}"
    
    return f"Could not find any UI element with name: '{name}' on the screen."

@mcp.tool()
def silent_mouse_click(x: int, y: int, button: str = 'left') -> str:
    """基于坐标的底层静默点击回退方案"""
    hwnd = _get_window_from_point(x, y)
    if not hwnd: return f"Failed: No window found at ({x}, {y})"
    try: cx, cy = win32gui.ScreenToClient(hwnd, (x, y))
    except Exception as e: return f"Failed to map coordinates: {e}"

    lparam = win32api.MAKELONG(cx, cy)
    if button.lower() == 'right':
        msg_down, msg_up, wparam = win32con.WM_RBUTTONDOWN, win32con.WM_RBUTTONUP, win32con.MK_RBUTTON
    else:
        msg_down, msg_up, wparam = win32con.WM_LBUTTONDOWN, win32con.WM_LBUTTONUP, win32con.MK_LBUTTON

    win32api.PostMessage(hwnd, msg_down, wparam, lparam)
    time.sleep(0.05)
    win32api.PostMessage(hwnd, msg_up, 0, lparam)
    return f"Silently clicked {button} at ({x}, {y})"

@mcp.tool()
def silent_keyboard_type(x: int, y: int, text: str) -> str:
    """基于坐标的底层静默键盘注入"""
    try:
        control = auto.ControlFromPoint(x, y)
        if control:
            if hasattr(control, 'SetValue'):
                control.SetValue(text)
                return f"Silently set value to ({x}, {y})"
            else:
                control.SetFocus()
                auto.SendKeys(text)
                return f"Focused and sent keys to ({x}, {y})"
    except Exception: pass

    hwnd = _get_window_from_point(x, y)
    if not hwnd: return f"Failed: No window found at ({x}, {y})"
    for char in text:
        win32api.PostMessage(hwnd, win32con.WM_CHAR, ord(char), 0)
        time.sleep(0.01)
    return f"Silently sent chars to ({x}, {y})"

if __name__ == "__main__":
    mcp.run(transport='stdio')