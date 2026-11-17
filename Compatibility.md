# 🧩 版本兼容说明

本页说明 `meme-emoji` 对 `meme-generator-rs` 的版本要求，以及**为什么不能和 Python 版混用**。

## 一句话结论

> [!WARNING]
> **本仓库只能用于 Rust 版 meme-generator-rs，不能用于 Python 版 meme-generator。**
>
> Python 用户请使用 [anyliew/meme_emoji](https://github.com/anyliew/meme_emoji)。

## 支持的依赖

| 依赖 | 要求 | 说明 |
| --- | --- | --- |
| `meme-generator-rs` 主程序 | 与本库同 `CORE_VERSION` | 核心结构（`Meme` / `MemeInfo` / `OptionValue`）变更时不兼容 |
| 编译所用 Rust | `1.93.1` 或 `stable` | 官方 CI 只为这两条工具链出产物 |
| 运行平台 | Windows x64 / macOS Intel / macOS ARM / Linux x64 / Linux ARM64 / Android ARM64 | 见 Releases |

> [!IMPORTANT]
> 动态库与主程序之间的 ABI 校验靠 `RUSTC_VERSION` 与 `CORE_VERSION` 两个常量。
> 两者任一不匹配，轻则日志告警，重则加载失败。

## 为什么不能混用 Python 版

| 维度 | Python 版（`meme_generator` 0.1.x） | Rust 版（`meme-generator-rs`） |
| --- | --- | --- |
| 表情定义 | `emoji/<key>/__init__.py` | `src/memes/<key>.rs` |
| 注册方式 | 运行期扫描 `meme_dirs` 目录 | 编译期 `register_meme!` 宏 + 动态库 |
| 复用方式 | 目录扔进去就能用 | 必须**重新编译**成 `.so` / `.dll` |
| 图像库 | Pillow / `pil_utils` | `skia-safe` |
| 配置项 | `meme_dirs`（目录列表） | `load_external_memes`（布尔开关） |
| 调用入口 | `meme` CLI / `meme_generator.app` | `meme` CLI / `server` |
| API 形状 | `POST /memes/{key}/`（multipart） | `POST /memes/{key}`（JSON + image_id） |

关键点：**两边是两套代码，不是同一份资源的两种加载方式。** Python 的 `emoji/` 目录对 Rust 版完全无效，
Rust 的动态库也不可能被 Python 版加载。

本仓库的表情是**按模块逐个从 [meme_emoji](https://github.com/anyliew/meme_emoji) 移植重写**的，
覆盖面以 `src/memes/` 与 `resources/images/` 的现状为准，可能略滞后于 Python 仓库。

## 如何确认版本

```bash
# 主程序版本
meme -h | head -3

# 库与核心版本（启动 server 时日志里会打）
RUST_LOG=debug meme list
```

用 Python 接口时也能读：

```python
from meme_generator import get_version
print(get_version())
```

## 产物命名规则

Releases 里的文件名形如：

```
meme-emoji-<平台>-<rust版本>.<扩展名>
meme-emoji-linux-x86_64-1.93.1.so
meme-emoji-windows-x86_64-stable.dll
```

选的时候对齐两件事：**平台** 和 **主程序编译所用的 Rust 版本**。

## 版本不匹配的典型症状

| 现象 | 说明 |
| --- | --- |
| `meme list` 里完全没有本仓库表情 | 库未加载（开关、路径、扩展名）或加载时被拒绝 |
| 日志 `version mismatch` / 符号错误 | `RUSTC_VERSION` 或 `CORE_VERSION` 不一致 |
| 表情能列出但生成 panic | 库与核心的调用约定变了，需重编译 |
| `Text is too long` 大量出现 | 字体缺失，常被误判成版本问题，先装字体 |
| 图片找不到 | 素材没复制到 `$MEME_HOME/resources/images` |

## 组合建议

| 你的情况 | 推荐做法 |
| --- | --- |
| 用官方 Releases 的主程序 | 装 `1.93.1` 列产物 |
| 自己 `cargo install` / 自己编译主程序 | 用同一工具链编译本库 |
| 用 Docker 镜像 `meetwq/meme-generator-rs:main` | 用 `stable` 列产物 |
| 想彻底避免版本问题 | 克隆本仓库，与主程序一起编译 |

## 相关页面

- 安装部署：[Install-Linux](Install-Linux) · [Install-Windows](Install-Windows) · [Install-Docker](Install-Docker)
- 加载机制：[Loading-External](Loading-External)
- 配置项：[Configuration](Configuration)
- 出错排查：[FAQ](FAQ)
