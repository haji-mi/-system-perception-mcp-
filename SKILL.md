---
name: System Perception DXGI Silent v3.0
description: 极低延迟的屏幕感知与纯后台静默操作系统控制，配备 UIAutomation 极致加速
version: "3.0.0"
author: OpenCode Agent
allowed-tools:
  - "invoke_ui_element"
  - "get_ui_tree"
  - "get_gpu_frame"
  - "silent_mouse_click"
  - "silent_keyboard_type"
---

# System Perception DXGI Silent

这是一个基于 DXGI (DirectX Graphics Infrastructure) 的高性能系统感知与**静默操控**技能，且拥有基于 UIAutomation 的极致性能优化。

## 工作流规范

1. **寻找与点击标准 UI 元素（首选：终极优化路线）**
   当你要点击“开始菜单”、桌面某个软件图标（如“Microsoft Edge”）或某个窗体上的标准按钮时，**不要**去截图分析坐标！
   - 直接使用 `invoke_ui_element(name="Microsoft Edge", action="double_click")`。
   - 这能在数毫秒内利用操作系统底层 UI 树将其找到并立刻触发，速度超越视觉数百倍！

2. **面对复杂或未知界面（回退：截图与坐标路线）**
   如果 `invoke_ui_element` 找不到目标（例如面对游戏画面、网页内嵌套画布等无法提取系统 UI 树的内容）：
   - 首先调用 `get_gpu_frame` 工具获取最新的桌面快照。
   - 依靠大模型的视觉推算出目标元素的绝对像素坐标 `(x, y)`。
   - 使用 `silent_mouse_click(x, y)` 注入点击消息，或使用 `silent_keyboard_type(x, y, text)` 注入文字。这些操作都是静默进行的，不会抢夺用户的物理鼠标指针。

3. **双重确认**
   无论是瞬间点击还是视觉点击，如果执行后需要确认，请再次拉取画面核实状态。
