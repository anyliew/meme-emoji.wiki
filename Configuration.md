# ⚙️ 配置文件

`meme-generator-rs` 的配置**只有一个来源**：软件根目录下的 `config.toml`。
先确定根目录，再谈配置。

## 软件根目录（`$MEME_HOME`）

`$MEME_HOME` 用于存放：配置文件、图片/字体资源、外部表情动态库、运行时临时文件。

| 场景 | 位置 |
| --- | --- |
| 默认（Linux / macOS） | `$HOME/.meme_generator` |
| 默认（Windows） | `C:\Users\<用户名>\.meme_generator` |
| 自定义 | 由环境变量 `MEME_HOME` 指定，优先级高于默认值 |

```bash
# Linux / macOS
export MEME_HOME=/data/meme_generator
```

```powershell
# Windows PowerShell
$env:MEME_HOME = "C:\meme-data"
```

典型结构：

```text
$MEME_HOME
├── config.toml
├── libraries
│   └── libmeme_emoji.so        # 本仓库产物
├── resources
│   ├── fonts
│   └── images
│       └── petpet
└── tmp
```

| 目录 | 用途 |
| --- | --- |
| `config.toml` | 程序配置 |
| `resources/images` | 表情素材图片 |
| `resources/fonts` | 字体资源 |
| `libraries` | 外部表情动态库（`.dll` / `.so` / `.dylib`） |
| `tmp` | 运行时临时文件（自动清理） |

## 默认配置

`$MEME_HOME/config.toml`：

```toml
[meme]
load_builtin_memes = true      # 是否加载内置表情包
load_external_memes = false    # 是否加载外部表情包
meme_disabled_list = []        # 禁用的表情包列表，填写表情的 key

[resource]
resource_url = "https://cdn.jsdelivr.net/gh/MemeCrafters/meme-generator-rs@"  # 下载内置表情图片/字体时的资源链接
download_fonts = true          # 是否下载字体

[font]
use_local_fonts = true         # 是否使用本地文件夹下的字体
default_font_families = ["Noto Sans SC", "Noto Color Emoji"]  # 默认字体

[encoder]
gif_max_frames = 200           # 限制生成的 gif 帧数

[api]
baidu_trans_appid = ""         # 百度翻译 API，部分表情需要使用
baidu_trans_apikey = ""        # 可在 百度翻译开放平台 (http://api.fanyi.baidu.com) 申请

[server]
host = "0.0.0.0"               # Web Server 监听地址
port = 2233                    # Web Server 端口
```

## 最小可用配置（加载本仓库）

只需要把 `load_external_memes` 打开：

```toml
[meme]
load_builtin_memes = true
load_external_memes = true      # ← 关键
```

前提是动态库已放在 `$MEME_HOME/libraries/`、素材已放在 `$MEME_HOME/resources/images/`，
步骤见 [Install-Linux](Install-Linux) / [Install-Windows](Install-Windows)。

## 配置项详解

### `[meme]` 表情加载

| 配置项 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `load_builtin_memes` | bool | `true` | 是否加载内核内置表情 |
| `load_external_memes` | bool | `false` | 是否扫描 `$MEME_HOME/libraries` 加载外部表情库 |
| `meme_disabled_list` | list[str] | `[]` | 禁用的表情 `key` 列表 |

> [!IMPORTANT]
> 与 Python 版不同，Rust 版**没有 `meme_dirs`**。外部表情只能以编译好的动态库形式加载，
> 不能直接指向一个装 `__init__.py` 的目录。

禁用示例：

```toml
[meme]
load_builtin_memes = true
load_external_memes = true
meme_disabled_list = ["petpet", "acacia_anan_holdsign"]
```

`key` 的两种查法：

```bash
meme list                 # 直接看
ls "$MEME_HOME/resources/images"   # 看素材目录名
```

### `[resource]` 图片/字体下载

| 配置项 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `resource_url` | str | jsDelivr 镜像 | `meme download` 使用的资源站前缀 |
| `download_fonts` | bool | `true` | `meme download` 时是否一并下载字体 |

> [!TIP]
> 使用本仓库时通常不需要关心这一段：素材随 Git 拉取，只有用内置表情时才需要 `meme download`。

### `[font]` 字体

| 配置项 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `use_local_fonts` | bool | `true` | 是否使用 `$MEME_HOME/resources/fonts` 下的字体 |
| `default_font_families` | list[str] | `["Noto Sans SC", "Noto Color Emoji"]` | 未显式指定字体时的回退字体 |

字体缺失是「文字变方块」和 `Text is too long` 的头号原因，见 [FAQ](FAQ)。

### `[encoder]` 编码限制

| 配置项 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `gif_max_frames` | int | `200` | 生成的 gif 最大帧数，超出会截断 |

### `[api]` 外部服务

| 配置项 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `baidu_trans_appid` | str | `""` | 百度翻译 APP ID |
| `baidu_trans_apikey` | str | `""` | 百度翻译密钥 |

仅个别表情（如 `dianzhongdian`）需要机器翻译。申请：<http://api.fanyi.baidu.com>。

### `[server]` Web Server

| 配置项 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `host` | str | `0.0.0.0` | 监听地址。仅本机访问可改 `127.0.0.1` |
| `port` | int | `2233` | 监听端口 |

> [!WARNING]
> 默认监听 `0.0.0.0`，即对局域网开放。公网部署请自行加鉴权与防火墙规则。

## 配置是否生效？

```bash
# 表情总数
meme list | wc -l

# 某个被禁用的表情应查不到
meme info petpet

# 看实际读取的根目录与配置
echo $MEME_HOME
ls "$MEME_HOME"
```

改配置后**必须重启** `meme` / `server`，程序只在启动时读取一次。

## 常见误区

- 把外部动态库放在项目源码目录的 `libraries/`，而不是 `$MEME_HOME/libraries/`
- 修改了 `MEME_HOME` 后，没有把 `config.toml` 与 `resources` 同步到新目录
- 修改配置后未重启进程
- 在 TOML 里写 Windows 反斜杠路径（`\` 是转义符，应写 `/`）

## 相关页面

- 安装部署：[Install-Linux](Install-Linux) · [Install-Windows](Install-Windows) · [Install-Docker](Install-Docker)
- 使用方法：[Usage-CLI](Usage-CLI) · [Usage-API](Usage-API) · [Usage-Web](Usage-Web)
- 加载机制：[Loading-External](Loading-External)
- 出错排查：[FAQ](FAQ)
