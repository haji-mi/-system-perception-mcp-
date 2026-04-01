# System Perception MCP Server

[English](README.md) | [简体中文](README_zh.md)

专为 AI Agent 设计的高性能 Model Context Protocol (MCP) 服务，使 AI 能够以超低延迟感知和控制 Windows 操作系统，且**完全不干扰用户的物理鼠标和键盘**。

## 🌟 核心特性

- **超低延迟屏幕感知**：彻底摒弃传统且缓慢的截图方案。利用 `dxcam` 直接从 GPU 显存 (DXGI) 抓取画面，结合 OpenCV 内存压缩，在 ~120 毫秒内将屏幕帧传递给 Agent。
- **后台静默控制**：消除了物理鼠标/键盘模拟（如 `pynput`）的脆弱性和干扰性。利用 `win32api` 和 `uiautomation` 在后台发送底层系统消息 (`PostMessage`)，静默调用 UI 元素。
- **UI 树解析 (`get_ui_tree`)**：瞬间读取标准 Windows 应用程序的 UI 可访问性树，跳过缓慢的视觉语言模型 (VLM) 坐标计算瓶颈。
- **瞬时执行 (`invoke_ui_element`)**：直接基于 UI 节点而非屏幕坐标触发标准系统元素（如桌面图标、按钮、文本框），响应时间不到一秒。

## 🛠️ 环境要求

- **操作系统**: Windows 10 / 11 (依赖 DXGI 和 Windows UIAutomation API)
- **Python**: 3.8+
- **Agent 框架**: 任何兼容 MCP 的客户端 (例如 Claude Desktop, DeerFlow)

## 📦 安装说明

1. 克隆此仓库:
   ```bash
   git clone <YOUR_GITHUB_REPO_URL>
   cd system-perception-mcp
   ```

2. 安装依赖项:
   ```bash
   pip install -r requirements.txt
   ```

## 🚀 暴露的工具列表

连接到 MCP 客户端后，LLM/Agent 可调用以下工具：

- `get_gpu_frame()`: 瞬间从 GPU 显存捕获当前屏幕帧。
- `get_ui_tree()`: 扫描并返回当前窗口的层级 UI 结构。
- `invoke_ui_element(element_name/id)`: 直接与特定的 UI 节点交互，不移动物理光标。
- `silent_mouse_click(x, y, hwnd)`: 向目标窗口内的特定坐标发送后台点击事件。
- `silent_keyboard_type(text, hwnd)`: 将击键直接注入后台应用程序的消息队列。

## 💡 为什么选择这种方案？

传统的视觉 AI Agent 依赖于截图并发送给 VLM，等待 2-4 秒计算坐标，然后再物理移动用户的光标。这种方式不仅缓慢、脆弱，还会导致 Agent 工作时用户无法正常使用电脑。

**System Perception MCP** 通过将计算机视觉与原生操作系统 UI 自动化融合，让 Agent 能够瞬间“看见”并在底层“隐形操作”，完美解决了这一痛点。

## 📝 许可证

MIT License