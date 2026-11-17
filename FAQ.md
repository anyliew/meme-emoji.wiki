# ❓ 常见问题

按「安装 → 加载 → 生成 → 更新 → 平台」的顺序整理，先定位属于哪一类再查。

---

## 一、安装相关

### Q1. 该下载哪个文件

两件事对齐：**平台** + **主程序编译所用的 Rust 版本**。

```
meme-emoji-<平台>-<rust版本>.<扩展名>
例：meme-emoji-linux-x86_64-1.93.1.so
```

不确定时看主程序日志里的 `rustc` 版本，或者干脆用本仓库源码自行编译。见 [Compatibility](Compatibility)。

### Q2. 编译报错找不到 `meme_generator_utils`

版本不匹配或依赖未更新：

```bash
cargo update
RUSTUP_TOOLCHAIN=1.93.1 cargo build --release
```

若仍然失败，确认 Git 拉的是最新代码：`git log --oneline -3`。

### Q3. 编译要多久 / 占多少空间

首次编译 `skia-safe` 很慢（低配机器 15 分钟以上），`target/` 可能到几个 GB。
只是用现成表情的话，直接下 Releases 里的产物即可，不必自己编译。

### Q4. Windows 上编译产物叫什么

`target\release\meme_emoji.dll`（视 crate 类型也可能带 `lib` 前缀）。
只要扩展名是 `.dll`、放在 `$env:MEME_HOME\libraries\` 下就能被扫描到。

---

## 二、表情加载相关

### Q5. `meme list` 里没有本仓库的表情

按顺序排查：

1. **`load_external_memes` 是否为 `true`**（默认是 `false`，最常见的坑）
2. **库是否在 `$MEME_HOME/libraries/`**，而不是项目源码目录下的 `libraries/`
3. **扩展名是否合法**：`.dll` / `.so` / `.dylib`
4. **是否重启进程**：只在启动时加载
5. **`echo $MEME_HOME`** 与放置路径是否一致

### Q6. 怎么确认库真的被加载了

启动 `server`，日志里找 `Loaded library ... with N memes`；或开 `RUST_LOG=debug` 看更详细输出。

### Q7. 日志提示版本不兼容

`RUSTC_VERSION` 或 `CORE_VERSION` 与主程序不一致。用与主程序同工具链 / 同核心版本重新编译本库，
或换对应列的 Releases 产物。详见 [Compatibility](Compatibility)。

### Q8. 放了多个表情库，同名表情冲突怎么办

以 `key` 为准，后加载的覆盖先加载的。想明确指定，用配置禁用其中一个：

```toml
[meme]
meme_disabled_list = ["acacia_anan_holdsign"]
```

### Q9. 某个表情莫名消失

检查是否被 `meme_disabled_list` 禁用；再看日志有无该 key 的加载失败记录。

---

## 三、生成效果相关

### Q10. 文字变成方块 / 豆腐块

缺字体。把字体放进 `$MEME_HOME/resources/fonts/`，同时装到系统并刷新缓存：

```bash
fc-cache -fv        # Linux
```

Windows 直接复制到 `C:\Windows\Fonts\`。见 [Install-Linux](Install-Linux#4-安装字体)。

### Q11. 报错 `Text is too long`

两种可能：

1. 字体没装 → 字体度量退化，文字被判超长（先装字体）
2. 文字确实超出该表情的文本框容量 → 缩短文字，或换表情

### Q12. 生成时报图片找不到

素材没复制：

```bash
cp -r resources/images/* "$MEME_HOME/resources/images/"
```

并且确认 `$MEME_HOME/resources/images/<key>/` 下的文件名与代码里引用的一致。

### Q13. 生成的 gif 帧数变少

触发 `[encoder] gif_max_frames` 截断（默认 200）。按需调大：

```toml
[encoder]
gif_max_frames = 400
```

### Q14. `meme preview` 之后找不到图片

输出在**当前工作目录**的 `result.png` / `result.gif`，没有 `--output` 参数。

### Q15. 生成的图里没有文字

部分表情文字可选（`min_texts = 0`）。用 `meme info <key>` 看 `default_texts`，
没有默认值时就不会画字，需要显式传 `--texts`。

---

## 四、更新与维护

### Q16. 更新后表情没变

1. 确认拉到了新提交：`cd meme-emoji && git log --oneline -3`
2. 重新覆盖动态库与素材
3. **重启进程**

### Q17. 只想更新图片，不想重编库

可以。素材与库是分开的：

```bash
git pull
cp -r resources/images/* "$MEME_HOME/resources/images/"
```

库没变的话无需替换（但要重启进程让它重新读素材缓存）。

### Q18. 仓库能放别的目录吗

能，本仓库与主程序通过 `$MEME_HOME` 交互，源码目录位置随意。
唯一要注意的是不要把它当成 `$MEME_HOME` 直接用（虽然本地测试时 `MEME_HOME=.` 也能跑）。

### Q19. 能禁用一批表情减少加载时间吗

能，用 `meme_disabled_list`。但注意库本身还是会 `dlopen`，禁用的只是注册环节。

---

## 五、平台相关

### Q20. Windows 提示缺少 VCRUNTIME140.dll

装最新 **Microsoft Visual C++ Redistributable**。

### Q21. Linux 提示 `libfontconfig.so` 找不到

```bash
apt install -y libfontconfig1 libfreetype6
```

### Q22. macOS 加载 `.dylib` 报签名 / 公证问题

自行编译的库一般无此问题；从网络下载的库可能被 Gatekeeper 拦，用 `xattr -d com.apple.quarantine <文件>` 解除。

### Q23. Docker 里怎么装本仓库

挂载 `/data`，把库放 `/data/libraries`、素材放 `/data/resources/images`，再打开 `load_external_memes`。
见 [Install-Docker](Install-Docker)。

### Q24. 中文乱码

Windows 控制台先 `chcp 65001`；Linux 确认 `LANG` 是 UTF-8。

---

## 六、参与贡献

### Q25. 我想投稿素材 / 提 PR

- 投稿：用 Issues 里的「素材投稿」模板 → [新建 issue](https://github.com/anyliew/meme-emoji/issues/new?template=feature.yml)
- 提 PR：表情放在 `src/memes/<key>.rs` + `resources/images/<key>/`，并在 `src/memes.rs` 补 `mod` 声明
  （可运行 `python generate_mods.py` 自动生成）

### Q26. 能直接把 Python 版的表情搬过来吗

不能直接搬，需要**逐个重写**为 Rust 实现（图像库、绘图 API 都不同）。详见 [Compatibility](Compatibility)。

---

## 还没解决？

提 issue 并附上：

1. 运行环境（系统与架构、主程序版本、本库编译所用 Rust 版本）
2. 执行的完整命令
3. 完整报错日志（`RUST_LOG=debug`）
4. 相关截图

> <https://github.com/anyliew/meme-emoji/issues>
