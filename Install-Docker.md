# 🐳 Docker 部署

适合不想在宿主机装 Rust 工具链的场景。镜像由上游提供，本仓库只需要把动态库和素材挂进容器。

> [!WARNING]
> 镜像若已升级到 **Python 版**语义（对应 `meme_generator 0.1.x`），将无法加载本仓库的 Rust 动态库。
> 本仓库只能配合 `meme-generator-rs` 使用，详见 [Compatibility](Compatibility)。

## 最快跑起来

```bash
docker run -d \
  --name=meme-generator \
  -p 2233:2233 \
  --restart always \
  meetwq/meme-generator-rs:main
```

启动后 API 可用：<http://127.0.0.1:2233>

此时只加载了镜像内置表情。要加载本仓库，继续看下一节。

## 容器里的目录约定

镜像的 `Dockerfile` 里固定了：

| 项 | 值 |
| --- | --- |
| `MEME_HOME` | `/data`（声明为 VOLUME） |
| 内置表情素材 | `/app/resources/images` |
| 字体 | `/usr/share/fonts/meme-fonts` |
| 监听端口 | `2233` |

外部表情动态库扫描的是 `$MEME_HOME/libraries`，即容器内 `/data/libraries`。

## 加载本仓库

### 1. 宿主机准备

```bash
# 拉取本仓库（要 resources/images）
git clone --depth 1 https://github.com/anyliew/meme-emoji /opt/meme-emoji

# 准备挂载目录
mkdir -p /opt/meme-data/libraries /opt/meme-data/resources/images

# 放入动态库（从 Releases 下载 stable 列，或自行编译）
cp libmeme_emoji.so /opt/meme-data/libraries/

# 放入表情素材
cp -r /opt/meme-emoji/resources/images/* /opt/meme-data/resources/images/
```

### 2. 打开外部表情开关

`/opt/meme-data/config.toml`：

```toml
[meme]
load_builtin_memes = true
load_external_memes = true      # ← 关键
meme_disabled_list = []
```

### 3. 启动容器

```bash
docker run -d \
  --name=meme-generator \
  -p 2233:2233 \
  --restart always \
  -v /opt/meme-data:/data \
  meetwq/meme-generator-rs:main
```

> [!TIP]
> - 挂载整个 `/data`，这样 `libraries`、`resources/images`、`config.toml` 一起生效
> - Windows 宿主机路径写法：`-v C:/meme-data:/data`

## docker-compose

```yaml
services:
  meme-generator:
    image: meetwq/meme-generator-rs:main
    container_name: meme-generator
    restart: always
    ports:
      - "2233:2233"
    volumes:
      - /opt/meme-data:/data
    environment:
      TZ: Asia/Shanghai
      RUST_LOG: info
```

```bash
docker compose up -d
```

### 环境变量

| 变量名 | 默认值 | 说明 |
| --- | --- | --- |
| `MEME_HOME` | `/data` | 软件根目录，镜像内已固定，一般不需要改 |
| `TZ` | `Asia/Shanghai` | 时区 |
| `RUST_LOG` | `info` | 日志等级，排错时可改 `debug` |

其余行为（是否加载内置表情、禁用列表、gif 帧数等）都走 `$MEME_HOME/config.toml`，见 [Configuration](Configuration)。

## 更新

```bash
# 更新表情仓库
cd /opt/meme-emoji && git pull
cp -r resources/images/* /opt/meme-data/resources/images/

# 更新镜像
docker pull meetwq/meme-generator-rs:main
docker compose up -d      # 或 docker restart meme-generator
```

> [!CAUTION]
> **更新动态库或素材后必须重启容器**，容器内进程不会重新扫描。

## 验证

```bash
# 看容器日志，应出现 Loaded library ... with ... memes
docker logs --tail 50 meme-generator

# 走一遍 API：先上传图片，再生成
IMG_ID=$(curl -s -X POST http://127.0.0.1:2233/image/upload \
  -H 'Content-Type: application/json' \
  -d "{\"type\":\"data\",\"data\":\"$(base64 -w0 avatar.jpg)\"}" | sed 's/.*"image_id":"\([^"]*\)".*/\1/')

RES_ID=$(curl -s -X POST http://127.0.0.1:2233/memes/petpet \
  -H 'Content-Type: application/json' \
  -d "{\"images\":[{\"name\":\"test\",\"id\":\"$IMG_ID\"}],\"texts\":[],\"options\":{}}" \
  | sed 's/.*"image_id":"\([^"]*\)".*/\1/')

curl -s "http://127.0.0.1:2233/image/$RES_ID" -o result.gif
file result.gif
```

接口细节见 [Usage-API](Usage-API)。

## 常见问题

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 容器启动后没有本仓库表情 | `load_external_memes` 仍为 `false` | 改 `/data/config.toml` 后重启 |
| 库放了但没加载 | 没挂载 `/data`，或挂到了错的路径 | 必须让 `/data/libraries` 出现在容器内 |
| 加载报符号/版本错误 | 镜像用的 Rust 版本与库不匹配 | 用 `stable` 列产物，或与镜像同工具链自行编译 |
| 生成时报图片找不到 | 没把 `resources/images` 放进 `/data` | 按上文复制素材 |
| 文字显示为方块 | 缺字体 | 把字体放进 `/data/resources/fonts` 后重启 |
| 端口冲突 | 2233 已被占用 | 改 `-p 2234:2233` |

更多问题见 [FAQ](FAQ)。
