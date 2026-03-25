# NCM 转换器

网易云音乐 NCM 格式转换为 MP3/FLAC 工具

## 简介

本程序用于将网易云音乐下载的 NCM 加密格式转换为通用的 MP3/FLAC 格式，支持保留歌曲元数据（标题、艺术家、专辑）和封面图片。

> ⚠️ **声明**：本程序由 AI 生成，仅供学习和个人使用。请尊重音乐版权，勿将转换后的音乐用于商业用途。

## 环境要求

- Python 3.7+
- Windows / macOS / Linux

## 安装

```bash
pip install -r requirements.txt
```

## 使用方法

### GUI 图形界面（推荐）

```bash
python ncm_gui.py
```

功能：
- 支持单个文件或整个文件夹转换
- 可选择输出格式（MP3/FLAC）
- 递归处理子文件夹
- 转换完成后可删除源文件
- 实时显示转换日志
- 自动保留歌曲元数据和封面

### 命令行版本

```bash
# 转换单个文件
python ncm_convert.py 歌曲.ncm

# 转换为指定格式
python ncm_convert.py 歌曲.ncm -o output.mp3
python ncm_convert.py 歌曲.ncm -f flac

# 转换整个文件夹
python ncm_convert.py ./music/

# 指定输出文件夹
python ncm_convert.py ./music/ -o ./output/

# 递归处理子文件夹
python ncm_convert.py ./music/ -o ./output/ -r
```

## 依赖

- ncmdump-py
- mutagen
- Pillow
- pycryptodome
- rich

## 注意事项

1. 本程序仅用于学习研究，请勿用于商业用途
2. 转换后的音乐文件请遵守相关版权法规
3. 部分 NCM 文件可能因加密方式不同而无法转换

## 技术参考

NCM 格式解密方案参考自开源项目：
- https://github.com/ww-rm/ncmdump-py
- https://github.com/nondanee/ncmdump
