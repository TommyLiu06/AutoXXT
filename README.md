# AutoXXT (ADB版)

基于 ADB + OpenCV 模板匹配的学习通自动观看工具。

原逻辑完整保留：
- 扫描未完成课程（橙色按钮模板）
- 进入课程后匹配播放按钮 / 备用播放按钮 / PDF 入口
- 视频播放时每 5 秒截图轮询播放键与重试键：检测到播放键判定完成，检测到重试键自动点击重试
- 播放结束后检查重试按钮
- 自动返回并继续下一个课程
- 课程坐标去重 + 滚动后重扫
- 支持按参数保存截图（默认关闭）；识别到模板时会在截图上画框与标签

## 环境要求

- Python 3.10+
- Android 平台 `adb` 命令可用
- 手机已开启 USB 调试并可被 `adb devices` 识别
- 可用的 Tk 环境（Linux 通常需要 `python3-tk`）

## 使用 venv

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 启动

```bash
python main.py
```

无窗口模式：

```bash
python main.py --headless
```

## ADB 参数

可选命令行参数：

- `--headless`：无窗口模式运行
- `--wait-minutes`：视频最长等待时间（分钟）
- `--serial`：ADB 设备序列号（多设备时建议设置）
- `--adb-path`：自定义 adb 可执行文件路径
- `--save-captures`：保存原始截图和标注截图（默认关闭）

可选环境变量（作为默认值）：

- `ADB_PATH`：自定义 adb 可执行文件路径（默认 `adb`）
- `ADB_SERIAL`：指定设备序列号（多设备时建议设置）

示例：

```bash
python main.py --headless --serial emulator-5554 --wait-minutes 20 --save-captures
```

## 截图输出

- 开启 `--save-captures`（或 GUI 勾选“保存截图与识别标注”）后：
- 原始截图：`captures/raw/`
- 标注截图：`captures/annotated/`

## 目录结构

```text
.
├── main.py
├── requirements.txt
├── assets/
│   └── templates/
│       ├── orange_button.png
│       ├── play_button.png
│       ├── play_button_2.png
│       ├── retry.png
│       └── pdf.png
└── xuexitong_adb/
    ├── adb_client.py
    ├── capture_recorder.py
    ├── config.py
    ├── gui.py
    ├── logging_utils.py
    ├── template_matcher.py
    └── watcher.py
```
