# Font Merge Tool

字体合并工具 - 将中文字体与英文等宽字体合并，生成适合编程使用的混合字体。

## 功能

- 合并中文字体和英文等宽字体（保留中文字体全部字形，用英文字体的 ASCII 字形替换对应字形）
- 自动下载 GitHub 上的开源字体
- 支持本地字体和远程 URL
- 自动缓存下载的字体，manifest 驱动增量构建
- Windows 下可一键安装/卸载

## 使用方法

```bash
python main.py download                     # 下载字体到缓存
python main.py build                        # 构建全部组合（增量）
python main.py build --profile dev          # 按 profile 构建
python main.py build LXGWWenKai+FiraCode    # 构建指定组合
python main.py build --force                # 强制重建
python main.py install                      # 安装到系统（Windows）
python main.py uninstall                    # 从系统卸载
python main.py clean                        # 清理输出目录
python main.py list                         # 列出可用字体
```

输出文件在 `fonts/output/` 目录（`.otf`），下载的字体缓存在 `fonts/cache/` 目录，构建状态记录在 `fonts/manifest.json`。

## 配置

编辑 `pyproject.toml` 中的 `[tool.font-merge]` 部分：

```toml
[tool.font-merge]
chinese-fonts = [
    { name = "LXGWWenKai", github = "https://github.com/lxgw/LxgwWenKai", download = "...", stars = 27754 },
]

english-fonts = [
    { name = "FiraCode", github = "https://github.com/tonsky/FiraCode", download = "...", stars = 82260 },
]

output-dir = "fonts/output"
cache-dir = "fonts/cache"
```

每个字体支持以下字段：

- `name`: 输出字体名称
- `github`: GitHub 仓库地址
- `download`: 下载链接（ZIP、7z、TTF/OTF 或本地路径）
- `stars`: GitHub Stars 数

## 已配置字体

共 10 款中文字体 × 20 款英文等宽字体 = 200 个组合。

### 中文字体 (10款)

| 字体                             | Stars | GitHub                                                                    |
| -------------------------------- | ----- | ------------------------------------------------------------------------- |
| 霞鹜文楷 LXGW WenKai             | 27.8k | [lxgw/LxgwWenKai](https://github.com/lxgw/LxgwWenKai)                     |
| 思源黑体 Source Han Sans         | 17.7k | [adobe-fonts/source-han-sans](https://github.com/adobe-fonts/source-han-sans) |
| 得意黑 Smiley Sans               | 15.0k | [atelier-anchor/smiley-sans](https://github.com/atelier-anchor/smiley-sans) |
| 更纱黑体 Sarasa Gothic           | 13.2k | [be5invis/Sarasa-Gothic](https://github.com/be5invis/Sarasa-Gothic)       |
| 思源宋体 Source Han Serif        | 9.9k  | [adobe-fonts/source-han-serif](https://github.com/adobe-fonts/source-han-serif) |
| 方舟像素字体 Ark Pixel           | 5.1k  | [TakWolf/ark-pixel-font](https://github.com/TakWolf/ark-pixel-font)       |
| Noto Sans SC                     | 4.2k  | [notofonts/noto-cjk](https://github.com/notofonts/noto-cjk)               |
| 朱雀仿宋 Zhuque Fangsong         | 3.7k  | [TrionesType/zhuque](https://github.com/TrionesType/zhuque)               |
| 缝合像素字体 Fusion Pixel        | 3.7k  | [TakWolf/fusion-pixel-font](https://github.com/TakWolf/fusion-pixel-font) |
| 最像素 Zpix                      | 3.1k  | [SolidZORO/zpix-pixel-font](https://github.com/SolidZORO/zpix-pixel-font) |

### 英文等宽字体 (20款)

| 字体            | Stars | GitHub                                                                        |
| --------------- | ----- | ----------------------------------------------------------------------------- |
| Fira Code       | 82.3k | [tonsky/FiraCode](https://github.com/tonsky/FiraCode)                         |
| Maple Font      | 30.5k | [subframe7536/maple-font](https://github.com/subframe7536/maple-font)         |
| Cascadia Code   | 28.0k | [microsoft/cascadia-code](https://github.com/microsoft/cascadia-code)         |
| Iosevka         | 23.6k | [be5invis/Iosevka](https://github.com/be5invis/Iosevka)                       |
| Source Code Pro | 20.5k | [adobe-fonts/source-code-pro](https://github.com/adobe-fonts/source-code-pro) |
| Monaspace       | 20.0k | [githubnext/monaspace](https://github.com/githubnext/monaspace)               |
| Hack            | 17.4k | [source-foundry/Hack](https://github.com/source-foundry/Hack)                 |
| JetBrains Mono  | 13.3k | [JetBrains/JetBrainsMono](https://github.com/JetBrains/JetBrainsMono)         |
| IBM Plex Mono   | 11.9k | [IBM/plex](https://github.com/IBM/plex)                                       |
| Monocraft       | 11.7k | [IdreesInc/Monocraft](https://github.com/IdreesInc/Monocraft)                 |
| Intel One Mono  | 11.6k | [intel/intel-one-mono](https://github.com/intel/intel-one-mono)               |
| Monoid          | 8.0k  | [larsenwork/monoid](https://github.com/larsenwork/monoid)                     |
| Fantasque Sans  | 7.5k  | [belluzj/fantasque-sans](https://github.com/belluzj/fantasque-sans)           |
| Hasklig         | 5.7k  | [i-tu/Hasklig](https://github.com/i-tu/Hasklig)                               |
| Mononoki        | 4.6k  | [madmalik/mononoki](https://github.com/madmalik/mononoki)                     |
| Recursive       | 4.0k  | [arrowtype/recursive](https://github.com/arrowtype/recursive)                 |
| Cozette         | 3.9k  | [the-moonwitch/Cozette](https://github.com/the-moonwitch/Cozette)             |
| Geist Mono      | 3.9k  | [vercel/geist-font](https://github.com/vercel/geist-font)                     |
| Victor Mono     | 3.8k  | [rubjo/victor-mono](https://github.com/rubjo/victor-mono)                     |
| Departure Mono  | 3.8k  | [rektdeckard/departure-mono](https://github.com/rektdeckard/departure-mono)   |

## 依赖

- Python 3.14+
- fonttools
- httpx
- py7zr

## 安装依赖

```bash
pip install fonttools httpx py7zr
```

## 原理

1. 下载/读取字体文件，解压到缓存目录
2. 以中文字体为基础，保留其全部字形与 cmap
3. 用 pen 协议按 `unitsPerEm` 比例缩放英文字体的 ASCII 字形轮廓
4. 将缩放后的轮廓替换到中文字体的对应字形中（TTF 写 glyf，CFF 写 charstring），并更新 `hmtx`
5. 删除垂直度量表以确保兼容性
6. 输出 OTF 格式

## 发布

推送到 `master` 分支（或推送 `v*` 标签、手动触发）后，GitHub Actions 会自动下载源码字体、构建全部组合并发布到 Release（`latest` 或对应标签），产物为按中文基字体分组的 10 个 `font-merge-<ChineseFont>.zip` 及 `SHA256SUMS.txt`。

## 许可证

各字体遵循其原有许可证。
