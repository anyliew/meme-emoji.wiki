<div align="center">

<img src="./picture/logo.png" width="180" alt="meme-emoji" />

# meme-emoji Wiki

**基于 [meme-generator-rs](https://github.com/MemeCrafters/meme-generator-rs) 的表情包扩展仓库（Rust 版）**

中文文档 · 安装部署 · 配置详解 · 使用示例 · 排错手册

</div>

---

## 这是什么

`meme-emoji` 是 `meme_emoji` 的 **Rust 移植版**：每个表情对应一个 Rust 模块（`src/memes/<key>.rs`），
编译后产出**一个动态库**（`.dll` / `.so` / `.dylib`），由 `meme-generator-rs` 主程序在启动时加载。

<img src="./picture/meme-emoji.jpg" alt="搭配演示架构图（仅供参考）" />

和 Python 版最大的区别：**Rust 版不会扫描目录**。表情必须在编译期注册进动态库，
所以「加载本仓库」= 把编译好的库放进 `$MEME_HOME/libraries/`，而不是在配置里写一个目录路径。

> [!WARNING]
> 本仓库为 **Rust 版**扩展，**不支持 Python 版 meme-generator**。
> Python 用户请使用 [anyliew/meme_emoji](https://github.com/anyliew/meme_emoji)。
> 原因与对照见 [Compatibility](Compatibility)。

## 快速开始

```bash
# 1) 从 Releases 下载与主程序 Rust 版本匹配的动态库
#    https://github.com/anyliew/meme-emoji/releases

# 2) 放进软件根目录的 libraries/
cp libmeme_emoji.so "$MEME_HOME/libraries/"

# 3) 复制表情素材（表情图片）
cp -r resources/images/* "$MEME_HOME/resources/images/"

# 4) 在 config.toml 打开外部表情加载
#    [meme]
#    load_external_memes = true
```

重启主程序后执行 `meme list`，能看到表情数量明显增加即为成功。详细步骤见下方对应教程。

## 📚 文档地图

### 安装部署

| 页面 | 内容 |
| --- | --- |
| [Install-Linux](Install-Linux) | Linux 下载/编译动态库、挂载到 `$MEME_HOME`、验证 |
| [Install-Windows](Install-Windows) | Windows `.dll` 放置方式与 PowerShell 常见坑 |
| [Install-Docker](Install-Docker) | 基于官方镜像的容器化部署与库挂载 |

### 配置与使用

| 页面 | 内容 |
| --- | --- |
| [Configuration](Configuration) | `$MEME_HOME` 与 `config.toml` 全部配置项解析 |
| [Usage-CLI](Usage-CLI) | `meme` 命令行的 list / info / preview / generate / run / download |
| [Usage-API](Usage-API) | HTTP API，以及 Python / Node.js 程序内调用 |
| [Usage-Web](Usage-Web) | 官方 Web 前端与自建部署 |
| [Loading-External](Loading-External) | 外部表情动态库的加载规则与排错 |

### 兼容与排错

| 页面 | 内容 |
| --- | --- |
| [Compatibility](Compatibility) | Rust 版本 / 核心版本要求、为什么不兼容 Python 版 |
| [FAQ](FAQ) | 高频问题，按安装/加载/生成/调用分类 |

### 表情列表

| 页面 | 内容 |
| --- | --- |
| [表情列表](%E8%A1%A8%E6%83%85%E5%88%97%E8%A1%A8) | 按 `key` 排序，含关键词、参数、选项与预览图 |

> 该页面由 GitHub Actions 在表情变更后自动重建，无需手动维护。

## 🔗 相关链接

| 分类 | 项目 | 地址 |
| --- | --- | --- |
| 上游 | meme-generator-rs | <https://github.com/MemeCrafters/meme-generator-rs> |
| 上游 | meme-generator-rs Wiki | <https://github.com/MemeCrafters/meme-generator-rs/wiki> |
| 文档 | meme-emoji Wiki | <https://github.com/anyliew/meme-emoji/wiki> |
| Python | meme_emoji | <https://github.com/anyliew/meme_emoji> |
| Python | crazy_emoji | <https://github.com/anyliew/crazy_emoji> |
| Python | furina_emoji | <https://gitcode.com/anyliew/furina_emoji> |
| Rust | meme-emoji | <https://github.com/anyliew/meme-emoji> |
| Rust | crazy-emoji | <https://github.com/anyliew/crazy-emoji> |
| Rust | jj-emoji | <https://github.com/anyliew/jj-emoji> |

## 参与贡献

- **投稿素材**：使用 [素材投稿模板](https://github.com/anyliew/meme-emoji/issues/new?template=feature.yml)
- **提 PR**：参考上游 [新表情编写指北](https://github.com/MemeCrafters/meme-generator-rs/wiki/%E6%96%B0%E8%A1%A8%E6%83%85%E7%BC%96%E5%86%99%E6%8C%87%E5%8C%97)
- **修文档**：直接编辑本 Wiki，或提 issue 指出错误

## 许可

沿用上游 [meme-generator-rs](https://github.com/MemeCrafters/meme-generator-rs) 的 **MIT License**，
本仓库许可证全文见 [LICENSE](https://github.com/anyliew/meme-emoji/blob/main/LICENSE)。

## 免责声明

- 本项目仅供学习和交流使用，禁止用于任何商业用途及违法用途
- 项目中的图片等资源均来自互联网，如有侵权请及时联系开发者删除
