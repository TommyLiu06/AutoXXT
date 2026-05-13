# AutoXXT (ADB版)

基于 ADB + OpenCV 模板匹配的学习通自动观看工具。

原逻辑完整保留：
- 扫描未完成课程（橙色按钮模板组）
- 进入课程后匹配播放按钮模板组 / PDF 入口模板组
- 视频播放时每 5 秒截图轮询播放键模板组与重试键模板组：检测到播放键判定完成，检测到重试键自动点击重试
- 播放结束后检查重试按钮
- 自动返回并继续下一个课程
- 课程坐标去重 + 滚动后重扫
- 支持按参数保存截图（默认关闭）；识别到模板时会在截图上画框与标签
- 每次运行会在 `logs/` 下生成带时间戳的日志文件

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

## 多模板命名规则

模板统一放在项目根目录的 `templates/` 目录。程序会按模板组自动扫描同组文件，组内取匹配度最高且超过阈值的结果。

支持的模板组：

- `orange_button`
- `play_button`
- `retry`
- `pdf`

命名规则：

```text
orange_button_1.png
orange_button_2.png
orange_button_3.png

play_button_1.png
play_button_2.png
play_button_3.png

retry_1.png
retry_2.png
pdf_1.png
pdf_2.png
```

也支持 `.jpg`、`.jpeg`、`.bmp`。例如新增 `pdf_3.png` 后，不需要改代码，程序启动后或运行中的下一次匹配都会自动参与 `pdf` 模板组匹配。

## 截图输出

- 开启 `--save-captures`（或 GUI 勾选“保存截图与识别标注”）后：
- 原始截图：`captures/raw/`
- 标注截图：`captures/annotated/`

## 日志输出

日志文件自动保存在项目根目录的 `logs/` 目录，文件名格式为：

```text
autoxxt_YYYYMMDD_HHMMSS.log
```

## 目录结构

```text
.
├── main.py
├── config.py
├── LICENSE
├── requirements.txt
├── logs/
├── templates/
│   ├── orange_button_1.png
│   ├── orange_button_2.png
│   ├── play_button_1.png
│   ├── play_button_2.png
│   ├── retry_1.png
│   ├── retry_2.png
│   ├── pdf_1.png
│   └── pdf_2.png
└── xuexitong_adb/
    ├── adb_client.py
    ├── capture_recorder.py
    ├── gui.py
    ├── logging_utils.py
    ├── template_matcher.py
    └── watcher.py
```

## 许可证

本项目使用 GPLv3 许可证，详见 `LICENSE`。
