# 💻 命令行制作表情

`meme-generator-rs` 自带命令行程序 `meme`（`meme-generator-cli`）。安装好主程序并加载本仓库后即可使用。

```bash
meme -h     # 查看总帮助
```

## 命令总览

| 命令 | 作用 |
| --- | --- |
| `meme list` | 列出所有已加载的表情 |
| `meme info <KEY>` | 查看某个表情的详细信息与专属参数 |
| `meme preview <KEY>` | 用默认（随机）参数生成一张预览图 |
| `meme generate <KEY> ...` | 指定图片/文字制作表情 |
| `meme run` | 启动 Web Server |
| `meme download` | 下载内置表情所需的图片与字体 |

## `meme list` 列出表情

```bash
meme list
```

输出形如：

```
acacia_anan_holdsign
ace_taffy
ace_taffy_ball
...
```

只确认本仓库是否加载成功：

```bash
# Linux
meme list | wc -l
meme list | grep acacia

# Windows PowerShell
(meme list).Count
meme list | Select-String acacia
```

## `meme info` 查看表情详情

```bash
meme info acacia_anan_holdsign
```

会给出关键词、需要几张图片 / 几段文字、默认文字、以及该表情的**专属参数**（名称、类型、默认值、取值范围）。
做表情前先看这个，可以少踩一半的坑。

## `meme preview` 生成预览图

```bash
meme preview acacia_anan_holdsign
```

> [!NOTE]
> 预览图固定输出到**当前工作目录**的 `result.png` / `result.gif`，没有 `--output` 参数。
> 想放到别处，先 `cd` 到目标目录再执行。

## `meme generate` 制作表情

基本语法：

```bash
meme generate <KEY> --images <图片...> --names <图片名...> --texts <文字...>
```

以本仓库的 `acacia_anan_holdsign` 为例（0 张图片、1 段文字）：

```bash
meme generate acacia_anan_holdsign --texts 你好呀
```

带专属参数的表情，先用 `-h` 看有哪些开关：

```bash
meme generate acacia_anan_holdsign -h
```

该表情支持指定模板编号（`number`，取值 1~4），不传则随机：

```bash
meme generate acacia_anan_holdsign --texts 你好呀 --number 2
```

需要头像的表情（如 `petpet`，属内核内置表情）按顺序传图片：

```bash
meme generate petpet --images avatar.jpg
```

### 参数书写约定

| 约定 | 说明 | 示例 |
| --- | --- | --- |
| `--images` 可跟多个路径 | 按表情要求的图片数量依次传入 | `--images a.jpg b.jpg` |
| `--names` 与图片一一对应 | 用于取「名字类」文案（不传则留空） | `--names 张三` |
| `--texts` 可跟多段文字 | 段与段之间用空格分隔 | `--texts 第一段 第二段` |
| 含空格的文字 | 用引号包裹 | `--texts "hello world"` |
| 布尔/数字参数 | 直接跟在命令后 | `--number 2`、`--circle true` |

### 一次生成多张

命令行一次只产出一个结果。批量时用 shell 循环：

```bash
mkdir -p out
for img in ./avatars/*.jpg; do
  name=$(basename "$img" .jpg)
  meme generate petpet --images "$img" --names "$name"
  mv result.gif "./out/$name.gif"
done
```

## `meme run` 启动 Web Server

```bash
meme run
```

监听地址与端口由 `config.toml` 的 `[server]` 段决定（默认 `0.0.0.0:2233`），见 [Configuration](Configuration)。
启动后可直接对接 [Web 前端](Usage-Web) 或走 [API](Usage-API)。

## `meme download` 下载内置资源

> [!TIP]
> **本仓库的素材随 Git 拉取，不需要执行这一步。**
> 只有当你也使用内核内置表情时，才需要下载它们所需的图片与字体。

```bash
meme download
```

下载内容落在 `$MEME_HOME/resources`，是否连带下载字体由 `[resource] download_fonts` 控制。

## 从源码运行

```bash
cargo run --release --bin meme -- list
cargo run --release --bin meme -- info acacia_anan_holdsign
cargo run --release --bin meme -- generate acacia_anan_holdsign --texts 你好
cargo run --release --bin server            # 启动 Web Server
```

## 常见问题

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 表情不存在 | key 拼错 / 库未加载 / 被禁用 | `meme list` 确认，检查 `load_external_memes` 与 `meme_disabled_list` |
| 图片路径不存在 | 相对路径按当前目录解析 | 用绝对路径或先 `cd` |
| 提示需要 N 段文字 | `min_texts` 未满足 | 按 `meme info` 提示补 `--texts` |
| 文字过长 | 超出该表情文本框容量 | 缩短文字，或换表情 |
| 生成的 gif 很短 | 触发 `gif_max_frames` 截断 | 调大该值 |
| 找不到 `result.png` | 输出在**当前目录** | `cd` 到执行目录查找 |

更多问题见 [FAQ](FAQ)。
