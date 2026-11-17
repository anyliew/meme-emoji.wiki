# 📦 加载外部表情

本仓库就是「外部表情库」的一种。搞懂这一页，既能装好 `meme-emoji`，也能装任何第三方表情库。

## 原理

Rust 版没有「扫描目录找表情」这一步。表情在**编译期**通过 `register_meme!` 宏注册进动态库，
主程序启动时 `dlopen` 这个库，调用其导出的注册函数把表情塞进全局表。

```text
src/memes/*.rs  ──编译──▶  libmeme_emoji.so
                                │  导出 register_memes(registry)
                                ▼
$MEME_HOME/libraries/*.so ──启动时 dlopen──▶ 主程序表情表
```

所以「装一个表情库」= 放库 + 放素材 + 打开开关，而不是改配置里的路径。

## 1. 准备两类文件

| 类型 | 说明 | 本仓库对应 |
| --- | --- | --- |
| 动态库 | `.dll` / `.so` / `.dylib` | Releases 里的 `meme-emoji-<平台>-<rust>.<ext>` |
| 素材 | 表情图片（部分表情还有字体） | 仓库里的 `resources/images/` |

## 2. 放到正确目录

先确认软件根目录：

```bash
echo $MEME_HOME          # 为空则默认 ~/.meme_generator
```

| 内容 | 目标路径 |
| --- | --- |
| 动态库 | `$MEME_HOME/libraries/` |
| 素材 | `$MEME_HOME/resources/images/` |
| 字体 | `$MEME_HOME/resources/fonts/` |

```bash
mkdir -p "$MEME_HOME/libraries" "$MEME_HOME/resources/images"
cp libmeme_emoji.so "$MEME_HOME/libraries/"
cp -r resources/images/* "$MEME_HOME/resources/images/"
```

典型结构：

```text
$MEME_HOME
├── config.toml
├── libraries
│   ├── libmeme_emoji.so
│   └── libmeme_generator_contrib.so
└── resources
    ├── fonts
    └── images
        ├── acacia_anan_holdsign
        └── petpet
```

> [!TIP]
> `libraries/` 下可以放**多个**库，启动时会逐个加载。
> 不同库出现同名表情时，后加载的会覆盖先加载的（以 `key` 为准），排查时留意。

## 3. 打开外部加载开关

`$MEME_HOME/config.toml`：

```toml
[meme]
load_builtin_memes = true
load_external_memes = true      # ← 关键，默认是 false
```

完整配置项见 [Configuration](Configuration)。

## 4. 重启并验证

外部库只在**进程启动时**加载，改库或改配置后必须重启 `meme` / `server`。

```bash
# 1) 数量对比
meme list | wc -l

# 2) 查具体表情
meme info acacia_anan_holdsign

# 3) 看日志（server 启动时）
#    正常会打印 Loaded library ... with N memes
```

## 5. 版本匹配

动态库与主程序必须「对得上」，涉及两项：

| 项 | 说明 |
| --- | --- |
| `RUSTC_VERSION` | 编译库所用的 Rust 版本 |
| `CORE_VERSION` | `meme_generator_core` 的版本 |

本仓库的 CI 会为 `stable` 和 `1.93.1` 各出一套产物，装的时候选与主程序一致的那一套。
日志若出现版本不一致的警告，轻则行为异常，重则加载失败。

> [!IMPORTANT]
> 最稳的做法是**用主程序同版本的源码自行编译**：
>
> ```bash
> git clone https://github.com/anyliew/meme-emoji
> cd meme-emoji
> cargo build --release
> ```
>
> 产物在 `target/release/`，直接复制到 `$MEME_HOME/libraries/`。

## 6. 常见问题

### 放了库但 `meme list` 没变化

按顺序查：

1. `load_external_memes` 是否为 `true`
2. 库是否在 `$MEME_HOME/libraries/`（**不是**项目源码目录下的 `libraries/`）
3. 扩展名是否为 `.dll` / `.so` / `.dylib`
4. 是否重启过进程
5. `echo $MEME_HOME` 与实际放置路径是否一致

### 日志出现版本不兼容警告

用与主程序同 Rust 版本 / 同 `meme_generator_core` 版本的源码重新编译本库。

### 表情能列出，但生成失败

多半是素材没放全：

- 检查 `$MEME_HOME/resources/images/<key>/` 是否存在
- 检查该目录下的文件名是否与代码里 `load_image("key/xxx.png")` 一致
- 文字类表情还要检查字体

### 想临时禁用某个表情

不用删库，用配置即可：

```toml
[meme]
meme_disabled_list = ["acacia_anan_holdsign"]
```

## 参考

- 官方外部表情示例：[MemeCrafters/meme-generator-contrib-rs](https://github.com/MemeCrafters/meme-generator-contrib-rs)
- 上游说明：[加载其他表情](https://github.com/MemeCrafters/meme-generator-rs/wiki/%E5%8A%A0%E8%BD%BD%E5%85%B6%E4%BB%96%E8%A1%A8%E6%83%85)
