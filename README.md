# AutoXXT

基于 ADB + OpenCV 模板匹配的学习通视频自动观看工具。

## ⚡快速开始⚡

### 0. 环境要求

- Android (推荐使用模拟器)
- 学习通 app
- Windows / WSL / Linux / MacOS
- Python 3.10+
- adb

克隆本项目:

```bash
git clone https://github.com/TommyLiu06/AutoXXT.git
```

或者下载 https://github.com/TommyLiu06/AutoXXT/archive/refs/heads/main.zip 并解压

Windows 平台推荐环境:
- MuMu 模拟器: https://mumu.163.com/download/
- Python: https://www.python.org/downloads/
- adb: https://developer.android.google.cn/tools/releases/platform-tools

若使用 WSL / Linux , python 与 adb 可直接通过系统包管理获取:

```bash
sudo apt install python3 adb
```

若要在 Linux 环境中使用 GUI , 需要安装 `python3-tk`:

```bash
sudo apt install python3-tk
```

### 1. 配置 Android 设备

首先在 Android 设备上安装学习通

若使用 MuMu 模拟器, 则会默认开启 adb, 但是需要在运行前连接. 通常使用以下命令:

```bash
adb connect 127.0.0.1:16384
```

若使用真实 Android 设备，则需手动开启 ADB

### 2. 创建并激活 venv

```bash
python -m venv .venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

如果在激活时遇到 “running scripts is disabled on this system” 的报错，需要修改 PowerShell 的执行脚本策略，运行:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

输入后，根据提示输入 `Y` 并回车确认，之后即可成功激活。

### 3. 首次启动 - 重要 ⚠️⚠️⚠️

启动前需打开学习通课程的 `章节` 界面。首次启动时，模板通常会因为分辨率不同的问题无法匹配。以下是 **两种** 解决方案，可 **任选其一** :

1. 将 Android 设备分辨率改为 900 * 1600 (MuMu 模拟器可在设备设置中更改)
2. 参考 templates 中的模板，制作自己的模板并替换。

**注意** : 若替换模板，请勿直接使用 Windows 截图。因为模拟器显示通常有缩放, Windows 截图获取的图像依然会分辨率不同。可以在启动时附加 `--save-capture` 参数，截图会保存在 `captures` 文件夹中。或者使用模拟器自带的截图功能。

### 4. 启动

先进入课程的 `章节` 页面

通常使用以下命令:

```bash
python main.py --headless
```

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

## 模板无法匹配的解决方案

若新的课程的播放按钮背景与已有模板差异太大，可能会出现无法匹配的情况。

此时，可以使用两种解决方案：

### 1. 调整模板匹配的置信度阈值

`config.py`

```python
ORANGE_THRESHOLD = 0.80  # 橙色按钮模板匹配的置信度阈值
PLAY_THRESHOLD = 0.85  # 播放按钮模板匹配的置信度阈值
RETRY_THRESHOLD = 0.99  # 重试按钮模板匹配的置信度阈值
PDF_THRESHOLD = 0.85  # PDF标识模板匹配的置信度阈值
```

### 2. 手动添加新模板

参考下面的 `多模板命名规则`

**注意** : 请勿直接使用 Windows 截图。因为模拟器显示通常有缩放, Windows 截图获取的图像依然会分辨率不同。可以在启动时附加 `--save-capture` 参数，截图会保存在 `captures` 文件夹中。或者使用模拟器自带的截图功能。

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
