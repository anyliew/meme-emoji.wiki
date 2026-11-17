# 🖥 Web 前端

不想敲命令行时，可以用现成的网页界面浏览和制作表情。前端只是 `server` 的一个客户端，
所以**必须先有一个跑起来的后端**。

## 在线使用

打开公共前端：<https://meme-frontend.pages.dev>

该页面托管在 Cloudflare Pages，默认连接 `http://localhost:2233`。你需要在本地运行
`meme-generator-rs` 后端，或在设置面板里改成其他可达的后端地址。

## 连接后端

首次打开时默认连 `http://localhost:2233`。后端在别处时：

1. 点击右上角 **⚙** 打开设置面板
2. 填入后端地址，例如 `http://your-server-ip:2233`
3. 点 **测试连接** 确认可达
4. 点 **保存**

配置存在浏览器 `localStorage`，下次打开自动沿用。

> [!WARNING]
> 前端在公网、后端在内网时，跨域会被浏览器拦。要么给后端配 CORS，
> 要么把前端和后端放在同一个域名下（用反向代理）。

## 功能

- **浏览**：网格展示全部表情模板，预览图懒加载
- **搜索**：按关键词 / 标签搜索，支持随机标签推荐
- **制作**：上传图片、输入文字、调整参数，实时预览
- **下载**：生成后直接下载
- **切换后端**：设置面板里可切换多个后端实例

## 本仓库的表情会出现在前端吗

会。前端读的是后端的表情列表。只要：

- `$MEME_HOME/libraries/` 里有本仓库动态库
- `config.toml` 里 `load_external_memes = true`

刷新前端即可看到新增表情。步骤见 [Install-Linux](Install-Linux) / [Install-Windows](Install-Windows)。

## 自建前端

仓库：<https://github.com/MemeCrafters/meme-generator-frontend>

### 前置条件

- Node.js >= 18
- 一个可访问的后端

### 构建

```bash
git clone https://github.com/MemeCrafters/meme-generator-frontend
cd meme-generator-frontend
npm install
npm run build
```

产物在 `dist/`，可直接丢给 Nginx / Cloudflare Pages / Vercel 之类的静态托管。

### 本地开发

```bash
npm run dev     # http://localhost:3000
```

### 反向代理部署

把 `src/api.ts` 里的 `DEFAULT_BASE` 改成相对路径（如 `/api`），再由 Nginx 转发：

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        root /path/to/dist;
        try_files $uri $uri/ /index.html;
    }

    location /api/ {
        proxy_pass http://127.0.0.1:2233/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

## 常见问题

| 现象 | 原因 | 处理 |
| --- | --- | --- |
| 页面一直转圈 | 后端没起或地址错 | `curl http://127.0.0.1:2233/memes/petpet` 自测 |
| 控制台报 CORS | 跨域被拦 | 同域反代，或给后端加 CORS 头 |
| 看不到本仓库表情 | 外部库没加载 | 检查 `load_external_memes` 与 `libraries/` |
| 预览图是空的 | 素材没复制 | 检查 `$MEME_HOME/resources/images` |

更多问题见 [FAQ](FAQ)。
