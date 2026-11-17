# 🔌 API 与程序调用

`meme-emoji` 没有独立的服务，它跟着主程序走。因此「调用本仓库」有三种方式，取决于你在哪一层用：

| 方式 | 适用场景 | 调用形态 |
| --- | --- | --- |
| HTTP API | 跨语言、跨机器、机器人后端转发 | `POST /memes/{key}` |
| Python 程序内调用 | Python 机器人（如 NoneBot） | `pip install meme-generator` |
| Node.js 程序内调用 | Node 机器人（如 Yunzai / Koishi） | `npm i @memecrafters/meme-generator` |

> [!IMPORTANT]
> 三种方式都读取同一个 `$MEME_HOME/config.toml`。只要 `load_external_memes = true`
> 且动态库在 `$MEME_HOME/libraries/`，本仓库的表情就全部可用。

## HTTP API

### 启动服务

```bash
meme run
# 或
cargo run --release --bin server
```

默认监听 `0.0.0.0:2233`，见 [Configuration](Configuration)。

### 调用流程

Rust 版的 API 是**三段式**：上传图片拿 `image_id` → 用 id 生成 → 用 id 取结果。

```python
import base64

import httpx

BASE = "http://127.0.0.1:2233"


def main():
    # 1) 上传图片
    with open("avatar.png", "rb") as f:
        data = base64.b64encode(f.read()).decode()
    resp = httpx.post(f"{BASE}/image/upload", json={"type": "data", "data": data})
    image_id = resp.json()["image_id"]

    # 2) 生成表情
    payload = {
        "images": [{"name": "test", "id": image_id}],
        "texts": [],
        "options": {"circle": True},
    }
    resp = httpx.post(f"{BASE}/memes/petpet", json=payload)
    result_id = resp.json()["image_id"]

    # 3) 取结果
    resp = httpx.get(f"{BASE}/image/{result_id}")
    with open("result.gif", "wb") as f:
        f.write(resp.content)


if __name__ == "__main__":
    main()
```

### 接口一览

| 方法与路径 | 作用 | 主要字段 |
| --- | --- | --- |
| `POST /image/upload` | 上传图片 | `type`（`data` / `url`）、`data` |
| `POST /memes/{key}` | 生成表情 | `images[{name,id}]`、`texts[]`、`options{}` |
| `GET /image/{id}` | 取图片二进制 | — |

> [!NOTE]
> 与 Python 版（`meme_generator`）的 `POST /memes/{key}/` multipart 形式**不兼容**，
> 迁移时不要照搬旧的 `-F images=@xxx` 写法。

### 无图表情示例

`acacia_anan_holdsign` 只需要文字，可以跳过上传：

```bash
curl -s -X POST http://127.0.0.1:2233/memes/acacia_anan_holdsign \
  -H 'Content-Type: application/json' \
  -d '{"images":[],"texts":["你好呀"],"options":{"number":2}}'
```

返回体里的 `image_id` 再拿去 `GET /image/{id}` 即可。

## Python 程序内调用

### 安装

```bash
pip install meme-generator
```

### 最小示例

```python
from meme_generator import Image, get_meme


def main():
    meme = get_meme("acacia_anan_holdsign")
    if meme is None:
        raise RuntimeError("meme not found: acacia_anan_holdsign")

    result = meme.generate([], ["你好呀"], {"number": 2})
    if isinstance(result, bytes):
        with open("result.png", "wb") as f:
            f.write(result)
    else:
        raise RuntimeError(str(result))


if __name__ == "__main__":
    main()
```

### 常用接口

```python
from meme_generator import (
    MemeSortBy,
    get_meme_keys,
    get_memes,
    get_version,
    search_memes,
)

print(get_version())
print(get_meme_keys(MemeSortBy.Key, False)[:10])
print(len(get_memes(MemeSortBy.DateModified, True)))
print(search_memes("举牌", True))
```

### 生成预览图

```python
from meme_generator import get_meme

meme = get_meme("acacia_anan_holdsign")
if meme is None:
    raise RuntimeError("meme not found")

result = meme.generate_preview({"number": 2})
if isinstance(result, bytes):
    with open("preview.png", "wb") as f:
        f.write(result)
```

更完整的用法可参考 [nonebot-plugin-memes](https://github.com/MemeCrafters/nonebot-plugin-memes)。

## Node.js 程序内调用

### 安装

```bash
pnpm add @memecrafters/meme-generator
# 或
npm i @memecrafters/meme-generator
```

要求 Node.js >= 20。

### 最小示例

```js
import { getMeme } from "@memecrafters/meme-generator";
import { writeFileSync } from "node:fs";

function unwrap(result) {
  if (result.type === "Ok") return result.field0;
  throw new Error(JSON.stringify(result.field0));
}

const meme = getMeme("acacia_anan_holdsign");
if (!meme) throw new Error("meme not found");

const result = meme.generate([], ["你好呀"], {
  number: { type: "Integer", field0: 2 },
});

writeFileSync("./result.png", unwrap(result));
```

### 常用接口

```js
import {
  getVersion,
  getMemeKeys,
  getMemes,
  searchMemes,
  MemeSortBy,
} from "@memecrafters/meme-generator";

console.log(getVersion());
console.log(getMemeKeys(MemeSortBy.Key, false));
console.log(getMemes(MemeSortBy.DateModified, true).length);
console.log(searchMemes("举牌", true));
```

### 资源检查

```js
import { Resources } from "@memecrafters/meme-generator";

Resources.checkResources();              // 同步检查
Resources.checkResourcesInBackground();  // 后台检查
```

更多接口见包内的 TypeScript 声明文件 `meme_generator_node/index.d.ts`。

## 接入聊天机器人

| 框架 | 插件 | 说明 |
| --- | --- | --- |
| NoneBot2 | [nonebot-plugin-memes](https://github.com/MemeCrafters/nonebot-plugin-memes) | 进程内调用 |
| NoneBot2 | [nonebot-plugin-memes-api](https://github.com/MemeCrafters/nonebot-plugin-memes-api) | 转发给独立 server |
| Yunzai | [yunzai-meme](https://github.com/ikechan8370/yunzai-meme) | 一般走 API |
| Koishi | [koishi-plugin-memes-api](https://github.com/lgc2333/koishi-plugin-memes-api) | 走 API |

## 部署检查清单

- [ ] `$MEME_HOME/libraries/` 下有本仓库动态库
- [ ] `$MEME_HOME/resources/images/` 下有本仓库素材
- [ ] `config.toml` 里 `load_external_memes = true`
- [ ] 字体已安装（否则文字可能是方块）
- [ ] 重启过调用方进程
- [ ] `meme info <key>` 能查到本仓库的表情
