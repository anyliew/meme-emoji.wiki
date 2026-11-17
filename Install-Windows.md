# 🪟 Windows 系统使用教程

本页讲解如何在 Windows 10 / 11 上把 `meme-emoji` 的 `.dll` 挂载到 `meme-generator-rs` 主程序上。

> [!NOTE]
> 命令默认在 **PowerShell** 中执行，示例软件根目录为 `C:\meme-generator`（即 `$env:MEME_HOME`）。
> 其他盘符/目录请自行替换。

## 0. 前置检查

| 检查项 | 命令 | 期望 |
| --- | --- | --- |
| 主程序是否可执行 | `meme -h` | 打印命令帮助 |
| 软件根目录 | `echo $env:MEME_HOME` | 为空则默认为 `C:\Users\<用户名>\.meme_generator` |
| 当前用户目录 | `echo $env:USERPROFILE` | 用于定位默认根目录 |

> [!WARNING]
> 如果执行 `python` 或 `meme` 时**弹出了 Microsoft Store**，说明系统里只有应用商店的占位别名，
> 需要在「设置 → 应用 → 高级应用设置 → 应用执行别名」中关闭同名别名。

## 1. 获取动态库

### 方式一：下载预编译产物（推荐）

打开 [Releases](https://github.com/anyliew/meme-emoji/releases)，按**主程序编译时使用的 Rust 版本**选择：

| 你的主程序用哪个 Rust 编译 | 下载哪个文件 |
| --- | --- |
| `stable` | `meme-emoji-windows-x86_64-stable.dll` |
| 固定 `1.93.1` | `meme-emoji-windows-x86_64-1.93.1.dll` |

### 方式二：自行编译

```powershell
# 需要 Rust 1.93.1 及以上
rustup toolchain install 1.93.1
git clone https://github.com/anyliew/meme-emoji C:\meme-emoji
cd C:\meme-emoji
$env:RUSTUP_TOOLCHAIN = "1.93.1"
cargo build --release
```

产物：`C:\meme-emoji\target\release\meme_emoji.dll`

## 2. 放入软件根目录

```powershell
# 建立目录
New-Item -ItemType Directory -Force "$env:MEME_HOME\libraries" | Out-Null
New-Item -ItemType Directory -Force "$env:MEME_HOME\resources\images" | Out-Null

# 放动态库
Copy-Item .\meme_emoji.dll "$env:MEME_HOME\libraries\" -Force
```

> [!IMPORTANT]
> 扩展名是 `meme_emoji.dll` 还是 `libmeme_emoji.dll` 取决于编译方式，
> 只要放在 `$env:MEME_HOME\libraries\` 下、扩展名为 `.dll` 即可被扫描到。

目录结构应类似：

```text
%MEME_HOME%
├── config.toml
├── libraries
│   └── meme_emoji.dll       ← 本仓库产物
├── resources
│   ├── fonts
│   └── images
└── tmp
```

## 3. 复制表情素材

```powershell
cd C:\meme-emoji
Copy-Item -Recurse -Force .\resources\images\* "$env:MEME_HOME\resources\images\"
```

> [!IMPORTANT]
> 只放 dll、不放图片，表现是表情能出现在 `meme list` 里，但生成时报文件找不到。

## 4. 安装字体

> [!IMPORTANT]
> 文字类表情依赖字体渲染。**字体缺失会导致文字变成方块，或抛 `Text is too long`。**

1. 下载字体：<https://github.com/anyliew/meme-generator-rs/tree/main/resources/fonts>
2. 复制到 `$env:MEME_HOME\resources\fonts\`
3. 同时安装到系统（部分表情按字体名查找）：

```powershell
Copy-Item .\resources\fonts\*.ttf "$env:MEME_HOME\resources\fonts\" -Force
Copy-Item .\resources\fonts\*.otf "$env:MEME_HOME\resources\fonts\" -Force

# 系统级安装（需要管理员权限的 PowerShell）
Copy-Item .\resources\fonts\*.ttf C:\Windows\Fonts\ -Force
Copy-Item .\resources\fonts\*.otf C:\Windows\Fonts\ -Force
```

也可以直接用主程序下载：

```powershell
meme download
```

## 5. 打开外部表情开关

配置文件位置：`$env:MEME_HOME\config.toml`（默认 `C:\Users\<用户名>\.meme_generator\config.toml`）。

```powershell
notepad "$env:MEME_HOME\config.toml"
```

> [!IMPORTANT]
> - **路径统一用正斜杠 `/`**，TOML 中反斜杠是转义符
> - `load_external_memes` 默认为 `false`，**必须改成 `true`**

```toml
[meme]
load_builtin_memes = true
load_external_memes = true      # ← 关键
meme_disabled_list = []
```

完整配置项见 [Configuration](Configuration)。

## 6. 验证是否加载成功

```powershell
# 方式一：列表情并计数
(meme list).Count

# 方式二：查本仓库特有的表情
meme info petpet

# 方式三：生成预览图
cd $env:TEMP
meme preview petpet
Get-ChildItem result.*
```

启动 `server` 时，日志出现 `Loaded library ... with ... memes` 即表示加载成功。

## 7. 日常更新

```powershell
cd C:\meme-emoji
git pull
Copy-Item -Recurse -Force .\resources\images\* "$env:MEME_HOME\resources\images\"
Copy-Item .\meme_emoji.dll "$env:MEME_HOME\libraries\" -Force
```

> [!CAUTION]
> 动态库与素材都是**启动时加载**的，替换后必须重启 `meme` / `server`。

## 8. 卸载 / 回滚

```powershell
Remove-Item "$env:MEME_HOME\libraries\meme_emoji.dll" -Force
# config.toml 中把 load_external_memes 改回 false
```

## 9. 常见问题速查

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| `meme list` 数量没变化 | `load_external_memes` 仍是 `false` | 改成 `true` 并重启 |
| 库放了但没加载 | 放到了项目目录而不是 `$env:MEME_HOME\libraries\` | `echo $env:MEME_HOME` 确认 |
| 提示缺少 VCRUNTIME140.dll | 系统缺 VC++ 运行库 | 安装最新 VC++ Redistributable |
| 加载报符号/版本错误 | 库与主程序的 Rust / 核心版本不一致 | 换对应版本或用同工具链自行编译 |
| 生成时报图片找不到 | 没有复制 `resources\images` | 按第 3 节复制素材 |
| 文字全是方块 | 缺字体 | 装字体后**重启终端** |
| 中文输出乱码 | 控制台代码页非 UTF-8 | 先执行 `chcp 65001` |

更多问题见 [FAQ](FAQ)。
