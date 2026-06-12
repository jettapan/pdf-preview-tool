"""
批量重命名预览图，去除后缀使其与原始PDF文件名匹配
去除的后缀模式：
  - _共N页
  - _PN_共N页
  - _crop
  - 以上组合（如 _共32页_crop、_P2_共24页_crop）

用法：
  python rename_clean.py              # 默认处理 preview/ 目录
  python rename_clean.py cropped      # 处理指定目录
"""

import os
import re
import sys

DEFAULT_DIR = "preview"

# 匹配需要去除的后缀模式：(_PN)?_共N页(_crop)?
SUFFIX_PATTERN = re.compile(r'(_P\d+)?_共\d+页(_crop)?$')


def clean_filename(filename):
    """去除文件名中的后缀，返回清理后的文件名"""
    name, ext = os.path.splitext(filename)
    new_name = SUFFIX_PATTERN.sub('', name)
    return new_name + ext


def main():
    target_dir_name = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_DIR
    target_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), target_dir_name)

    if not os.path.isdir(target_dir):
        print(f"错误：目录不存在 -> {target_dir}")
        return

    files = [f for f in os.listdir(target_dir)
             if f.lower().endswith(('.png', '.jpg', '.jpeg'))]

    if not files:
        print("未找到图片文件")
        return

    print("=" * 50)
    print("  预览图文件名清理工具")
    print("=" * 50)
    print(f"\n在 {target_dir_name}/ 目录下找到 {len(files)} 个图片文件\n")

    # 收集需要重命名的文件
    changes = []
    for filename in sorted(files):
        new_filename = clean_filename(filename)
        if new_filename != filename:
            changes.append((filename, new_filename))

    if not changes:
        print("所有文件名已是清洁状态，无需重命名。")
        return

    print(f"需要重命名 {len(changes)} 个文件：\n")
    for old, new in changes:
        print(f"  {old}")
        print(f"  -> {new}\n")

    # 检查冲突
    target_names = [new for _, new in changes]
    duplicates = [name for name in target_names if target_names.count(name) > 1]
    if duplicates:
        print(f"⚠ 检测到冲突（重命名后文件名重复）：")
        for dup in set(duplicates):
            print(f"  {dup}")
        print()

    confirm = input("确认执行重命名？(y/N): ").strip().lower()
    if confirm != 'y':
        print("已取消。")
        return

    # 执行重命名
    renamed = 0
    skipped = 0

    for old, new in changes:
        old_path = os.path.join(target_dir, old)
        new_path = os.path.join(target_dir, new)

        if os.path.exists(new_path):
            print(f"  跳过（目标已存在）: {old} -> {new}")
            skipped += 1
            continue

        os.rename(old_path, new_path)
        print(f"  ✓ {old} -> {new}")
        renamed += 1

    print(f"\n完成：重命名 {renamed}，跳过 {skipped}")
    print(f"文件保存在: {target_dir}")


if __name__ == "__main__":
    main()
