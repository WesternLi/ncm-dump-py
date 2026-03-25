#!/usr/bin/env python3
"""
网易云音乐 NCM 格式转换为 MP3/FLAC 工具
"""

import os
import sys
import argparse
from pathlib import Path

try:
    from ncmdump import NeteaseCloudMusicFile
except ImportError:
    print("请先安装依赖: pip install ncmdump-py")
    sys.exit(1)


def convert_file(ncm_path, output_path=None, output_format=None):
    """转换单个ncm文件"""
    ncm_path = Path(ncm_path)
    
    if not ncm_path.exists():
        print(f"[错误] 文件不存在: {ncm_path}")
        return False
    
    try:
        ncmfile = NeteaseCloudMusicFile(str(ncm_path))
        ncmfile.decrypt()
        
        if output_path is None:
            output_path = ncm_path.with_suffix('')
        else:
            output_path = Path(output_path)
        
        if output_format:
            output_path = output_path.with_suffix(f'.{output_format}')
        
        ncmfile.dump_music(str(output_path))
        
        title = ncmfile.music_metadata.name
        artist = ', '.join(ncmfile.music_metadata.artists) if ncmfile.music_metadata.artists else 'Unknown'
        print(f"[成功] {title} - {artist}")
        print(f"       保存为: {output_path}")
        
        return True
        
    except Exception as e:
        print(f"[错误] 转换失败: {ncm_path}")
        print(f"       原因: {e}")
        return False


def convert_folder(folder_path, output_folder=None, output_format=None, recursive=False):
    """批量转换文件夹中的ncm文件"""
    folder_path = Path(folder_path)
    
    if not folder_path.exists():
        print(f"[错误] 文件夹不存在: {folder_path}")
        return
    
    if output_folder:
        output_folder = Path(output_folder)
        output_folder.mkdir(parents=True, exist_ok=True)
    
    pattern = '**/*.ncm' if recursive else '*.ncm'
    ncm_files = list(folder_path.glob(pattern))
    
    if not ncm_files:
        print(f"[提示] 未找到ncm文件: {folder_path}")
        return
    
    print(f"[信息] 找到 {len(ncm_files)} 个ncm文件\n")
    
    success_count = 0
    for ncm_file in ncm_files:
        if output_folder:
            output_path = output_folder / ncm_file.name
            output_path = output_path.with_suffix('')
            if output_format:
                output_path = output_path.with_suffix(f'.{output_format}')
        else:
            output_path = None
        
        if convert_file(ncm_file, output_path, output_format):
            success_count += 1
    
    print(f"\n[完成] 成功转换 {success_count}/{len(ncm_files)} 个文件")


def main():
    parser = argparse.ArgumentParser(
        description='网易云音乐NCM格式转换为MP3/FLAC',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例用法:
  python ncm_convert.py song.ncm
  python ncm_convert.py song.ncm -o output.mp3
  python ncm_convert.py songs/
  python ncm_convert.py songs/ -o output/ -f flac
  python ncm_convert.py songs/ -o output/ -r
        '''
    )
    
    parser.add_argument('input', help='ncm文件或文件夹路径')
    parser.add_argument('-o', '--output', help='输出路径（文件或文件夹）')
    parser.add_argument('-f', '--format', choices=['mp3', 'flac'], 
                       help='输出格式 (mp3 或 flac)')
    parser.add_argument('-r', '--recursive', action='store_true',
                       help='递归处理子文件夹')
    
    args = parser.parse_args()
    
    input_path = Path(args.input)
    
    if input_path.is_file():
        convert_file(input_path, args.output, args.format)
    elif input_path.is_dir():
        convert_folder(input_path, args.output, args.format, args.recursive)
    else:
        print(f"[错误] 路径不存在: {input_path}")


if __name__ == '__main__':
    main()
