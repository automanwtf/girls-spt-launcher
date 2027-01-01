# 少女塔科夫 - SPT 游戏启动器

一个为 **SPT（离线版逃离塔科夫）5.0.1** 制作的精美游戏启动器，采用 Windows 分层窗口（`UpdateLayeredWindow`）实现逐像素 alpha 透明，彻底消除传统窗口的紫边/黑边问题。

界面由 PIL 合成一张带真实 alpha 通道的 PNG 后显示，菜单列包含四个按钮：**服务器 / 客户端 / GM-Mod / EXIT**，人物立绘带白边描边效果。

## 界面预览

![启动器界面](preview.png)

菜单列按钮（从上到下）：

| 按钮 | 功能 |
|---|---|
| 服务器 | 启动 `SPT.Server.exe`（SPT 服务端） |
| 客户端 | 启动 `SPT.Launcher.exe`（游戏客户端） |
| GM-Mod | 打开 `MGModEditor.exe`（MG-Mod 图形化编辑器） |
| EXIT | 退出启动器 |

## 特性

- **逐像素 alpha 透明**：用 `UpdateLayeredWindow` + 带 alpha 通道的 PNG，无紫边黑边
- **高 DPI 感知**：自动适配高 DPI 屏幕，点击不偏移
- **字体精确还原**：按 PSD 设计稿精确对齐字体位置（华文彩云 / 华文琥珀 / Dungeon）
- **按钮悬停高亮**：鼠标悬停按钮时金色高亮
- **托盘菜单**：右键系统托盘图标可快速启动 / 显示隐藏 / 退出

## 环境要求

- **操作系统**：Windows 10 / 11（64 位）
- **Python**：3.13（源码运行需要）
- **依赖**：Pillow（PIL）
- **游戏**：SPT 5.0.1（离线版逃离塔科夫，客户端 `1.3.5.1.48982`）

## 运行方式

### 方式一：直接运行打包好的 exe

从 [Releases](../../releases) 下载 `girls_spt.exe`，放到 **SPT 根目录**（与 `SPT_Runtime` 同级），双击运行即可。

> ⚠️ exe 必须放在 SPT 根目录，因为启动器通过相对路径定位 `SPT_Runtime\SPT.Server.exe`、`SPT.Launcher.exe` 等程序。

### 方式二：源码运行

```bash
pip install Pillow
python girls_spt.py
```

## 打包（PyInstaller）

```bash
python -m PyInstaller --noconfirm --onefile --noconsole \
  --name girls_spt \
  --icon launcher_icon.ico \
  --add-data "gf2_bg.png;." \
  --add-data "gf2_character.png;." \
  girls_spt.py
```

打包后 exe 在 `dist\girls_spt.exe`。

## 依赖的字体

启动器使用以下字体（均为 Windows 自带或随系统字体安装）：

| 字体 | 用途 | 文件 |
|---|---|---|
| 华文彩云 | 标题「少女塔科夫」 | `STCAIYUN.TTF` |
| 华文琥珀 | 「服务器 / 客户端」 | `STHUPO.TTF` |
| Dungeon | 「GM-Mod / EXIT / greed」 | `dungeon.TTF` |

## 依赖的游戏程序路径

启动器按相对路径定位以下程序（均相对于 SPT 根目录）：

| 程序 | 相对路径 |
|---|---|
| SPT 服务端 | `SPT_Runtime\SPT.Server.exe` |
| 游戏客户端 | `SPT_Runtime\SPT.Launcher.exe` |
| Greed 游戏 | `Greed.exe` |
| MG-Mod 编辑器 | `SPT_Runtime\user\mods\MGMod\MGModEditor.exe` |

## 文件说明

| 文件 | 说明 |
|---|---|
| `girls_spt.py` | 启动器源码（Python + PIL） |
| `gf2_bg.png` | 背景卡片图 |
| `gf2_character.png` | 人物立绘（带白边） |
| `launcher_icon.ico` | 启动器图标 |

## 致谢

- 界面设计稿参考 PSD 源文件 `未标题-1.psd`
- 字体版权归原作者所有

## 版权声明

本项目仅用于个人学习与交流，遵循以下版权说明：

- **角色立绘**：界面中的人物立绘为《少女前线2：追放》角色「可露凯（HK416）」，其著作权归游戏开发商 **上海散爆网络科技有限公司** 所有，角色设计画师为 **四骑**。该素材仅供个人学习与非商业用途，请勿用于任何商业行为。
- **背景及图标**：`gf2_bg.png`、`launcher_icon.ico` 等素材若涉及第三方权利，版权归原权利人所有。
- **字体**：本启动器使用的「华文彩云」「华文琥珀」「Dungeon」等字体版权归各自字体厂商/作者所有。
- **本启动器代码**：除上述第三方素材外，`girls_spt.py` 的代码可自由学习、修改与分发。

如相关权利人认为本项目中的任何素材侵犯了您的合法权益，请通过 GitHub Issues 联系删除，我们将第一时间处理。
