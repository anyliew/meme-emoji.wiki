# 🐧 Linux 系统使用教程

本页讲解如何在 Linux 上把 `meme-emoji` 的动态库挂载到 `meme-generator-rs` 主程序上。

> [!NOTE]
> 命令默认以 `root` 执行，示例软件根目录为 `/opt/meme-generator`（即 `$MEME_HOME`）。
> 非 root 用户请自行替换路径，并在需要时加 `sudo`。

## 0. 前置检查

先确认主程序本身是通的，否则后面无法定位问题。

| 检查项 | 命令 | 期望 |
| --- | --- | --- |
| 主程序是否可执行 | `meme -h` | 打印命令帮助 |
| 软件根目录 | `echo $MEME_HOME` | 为空则默认为 `~/.meme_generator` |
| 动态库依赖 | `ldd --version` | 有输出即可 |
| 字体库 | `fc-list \| head` | 有输出即可 |

缺依赖时补齐（Debian / Ubuntu）：

```bash
apt update
apt install -y libfontconfig1-dev libfreetype6-dev fontconfig
```

> [!IMPORTANT]
> 主程序、本仓库动态库、字体资源三者必须都指向**同一个** `$MEME_HOME`。
> 常见错误是把库放进项目源码目录的 `libraries/`，而主程序读的是 `$MEME_HOME/libraries/`。

## 1. 获取动态库

### 方式一：下载预编译产物（推荐）

打开 [Releases](https://github.com/anyliew/meme-emoji/releases)，按**主程序编译时使用的 Rust 版本**选择一列：

| 你的主程序用哪个 Rust 编译 | 下载哪一列 |
| --- | --- |
| `stable`（自行 `cargo install` / 官方镜像） | `meme-emoji-linux-x86_64-stable.so` |
| 固定 `1.93.1` | `meme-emoji-linux-x86_64-1.93.1.so` |
| ARM64 服务器 | 选 `linux-aarch64` 对应文件 |

> [!WARNING]
> 选错版本可能加载失败或运行时不稳定。不确定时先看主程序日志里的 `rustc` 版本，
> 或统一改用 `1.93.1` 自行编译一次。

### 方式二：自行编译

```bash
# 需要 Rust 1.93.1 及以上
rustup toolchain install 1.93.1
git clone https://github.com/anyliew/meme-emoji /opt/meme-emoji
cd /opt/meme-emoji
RUSTUP_TOOLCHAIN=1.93.1 cargo build --release
```

产物：`target/release/libmeme_emoji.so`

## 2. 放入软件根目录

```bash
# 确认根目录存在
mkdir -p "$MEME_HOME/libraries" "$MEME_HOME/resources/images"

# 放动态库
cp libmeme_emoji.so "$MEME_HOME/libraries/"
```

目录结构应类似：

```text
$MEME_HOME
├── config.toml
├── libraries
│   └── libmeme_emoji.so     ← 本仓库产物
├── resources
│   ├── fonts
│   └── images
└── tmp
```

## 3. 复制表情素材

Rust 版表情在运行时按 `resources/images/<key>/<文件名>` 路径取图，**素材必须一起放进去**：

```bash
cd /opt/meme-emoji
cp -r resources/images/* "$MEME_HOME/resources/images/"
```

> [!IMPORTANT]
> 只放动态库、不放图片，表现是表情能出现在 `meme list` 里，但 `meme generate` 时报文件找不到。

## 4. 安装字体

> [!IMPORTANT]
> 文字类表情依赖字体渲染。**字体缺失会导致文字变成方块，或抛 `Text is too long`。**

```bash
# 1) 从上游仓库取字体
git clone --depth 1 https://github.com/anyliew/meme-generator-rs /tmp/mgr
mkdir -p "$MEME_HOME/resources/fonts"
cp /tmp/mgr/resources/fonts/* "$MEME_HOME/resources/fonts/"

# 2) 建立字体缓存（系统级识别，部分表情依赖系统字体）
mkdir -p /usr/share/fonts/meme
cp /tmp/mgr/resources/fonts/* /usr/share/fonts/meme/
fc-cache -fv

# 3) 确认
fc-list | grep -iE "Noto Sans SC|FZ" | head
```

也可以直接用主程序下载：

```bash
meme download    # 按 config.toml 里 [resource] 的地址拉取图片与字体
```

## 5. 打开外部表情开关

配置文件位置：`$MEME_HOME/config.toml`（默认 `~/.meme_generator/config.toml`）。

> [!IMPORTANT]
> - 该文件在程序首次运行时自动生成；不存在时手动创建
> - `load_external_memes` 默认为 `false`，**必须改成 `true`**，否则动态库不会被加载

```toml
[meme]
load_builtin_memes = true
load_external_memes = true      # ← 关键
meme_disabled_list = []
```

完整配置项见 [Configuration](Configuration)。

## 6. 验证是否加载成功

```bash
# 方式一：列表情并计数（装载本库前后数量应有明显变化）
meme list | wc -l

# 方式二：查本仓库特有的表情
meme info petpet

# 方式三：生成预览图（输出到当前目录 result.png / result.gif）
cd /tmp && meme preview petpet && ls -l result.*
```

启动 `server` 时，日志出现类似 `Loaded library ... with ... memes` 即表示加载成功。

## 7. 日常更新

```bash
# 只更新表情素材（新版本库未发布时也可以先同步图片）
cd /opt/meme-emoji && git pull
cp -r resources/images/* "$MEME_HOME/resources/images/"

# 更新动态库：重新下载或重新编译后覆盖
cp libmeme_emoji.so "$MEME_HOME/libraries/"
```

> [!CAUTION]
> 动态库与素材都是**启动时加载**的，替换后必须重启 `meme` / `server`，进程不会热加载。

## 8. 卸载 / 回滚

```bash
# 移除本仓库的库与素材
rm -f "$MEME_HOME/libraries/libmeme_emoji.so"

# 关闭外部表情加载
# config.toml 中把 load_external_memes 改回 false
```

素材目录可以按 `key` 逐个删，也可以整体清空后重新 `meme download`。

## 9. 常见问题速查

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| `meme list` 数量没变化 | `load_external_memes` 仍是 `false` | 改成 `true` 并重启 |
| 库放了但没加载 | 放到了项目目录而不是 `$MEME_HOME/libraries/` | 用 `echo $MEME_HOME` 确认路径 |
| 加载报符号/版本错误 | 库与主程序的 Rust / 核心版本不一致 | 换对应版本的库，或用同工具链自行编译 |
| 生成时报图片找不到 | 没有复制 `resources/images` | 按第 3 节复制素材 |
| 文字全是方块 | 缺字体或未刷新缓存 | 装字体后 `fc-cache -fv` |
| `Text is too long` | 字体度量异常，或文字确实超长 | 先装字体；仍报错说明文字超长 |

更多问题见 [FAQ](FAQ)。
