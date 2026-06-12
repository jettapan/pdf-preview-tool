"""
批量生成PDF预览图
- 提取PDF指定页渲染为图片（运行时交互选择第1页或第2页）
- 文件名保留原始关键信息 + 页数标注
- 输出到 preview/ 目录
"""

import os
import sys

import fitz  # PyMuPDF

PDF_DIR = "pdf"
PREVIEW_DIR = "preview"
DPI = 150  # 预览图分辨率


def get_page_count(pdf_path):
    """获取PDF总页数"""
    doc = fitz.open(pdf_path)
    count = doc.page_count
    doc.close()
    return count


def render_page(pdf_path, output_path, page_num=1, dpi=DPI):
    """渲染PDF指定页为图片，page_num 从1开始"""
    doc = fitz.open(pdf_path)
    page_index = page_num - 1
    if page_index < 0 or page_index >= doc.page_count:
        doc.close()
        raise ValueError(f"页码 {page_num} 超出范围（共 {doc.page_count} 页）")
    page = doc[page_index]
    zoom = dpi / 72
    mat = fitz.Matrix(zoom, zoom)
    pix = page.get_pixmap(matrix=mat)
    pix.save(output_path)
    doc.close()


def build_preview_filename(original_name, page_count, page_num=1):
    """构建预览图文件名：原文件名_共N页.png（非首页时标注页码）"""
    base = os.path.splitext(original_name)[0]
    if page_num == 1:
        return f"{base}_共{page_count}页.png"
    return f"{base}_P{page_num}_共{page_count}页.png"


def main():
    pdf_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), PDF_DIR)
    preview_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), PREVIEW_DIR)

    if not os.path.isdir(pdf_dir):
        print(f"错误：PDF目录不存在 -> {pdf_dir}")
        sys.exit(1)

    os.makedirs(preview_dir, exist_ok=True)

    pdf_files = sorted(f for f in os.listdir(pdf_dir) if f.lower().endswith(".pdf"))
    if not pdf_files:
        print("未找到PDF文件")
        sys.exit(0)

    print("=" * 50)
    print("  PDF 预览图生成工具")
    print("=" * 50)
    print(f"\n在 {PDF_DIR}/ 目录下找到 {len(pdf_files)} 个PDF文件：")
    for f in pdf_files:
        print(f"  - {f}")

    # 批量选择预览页
    print("\n请选择导出哪一页作为预览图：")
    print("  [1] 第1页（默认）")
    print("  [2] 第2页")
    while True:
        choice = input("请选择 [1]: ").strip()
        if not choice or choice == "1":
            page_num = 1
            break
        if choice == "2":
            page_num = 2
            break
        print("无效选择，请输入 1 或 2")

    page_label = f"第{page_num}页" if page_num > 1 else "首页"
    print(f"\n已选择：导出{page_label}作为预览图")
    print("开始处理...\n")

    success = 0
    failed = 0

    for i, filename in enumerate(pdf_files, 1):
        pdf_path = os.path.join(pdf_dir, filename)
        try:
            page_count = get_page_count(pdf_path)
            preview_name = build_preview_filename(filename, page_count, page_num)
            output_path = os.path.join(preview_dir, preview_name)

            render_page(pdf_path, output_path, page_num)

            file_size_kb = os.path.getsize(output_path) / 1024
            print(f"[{i}/{len(pdf_files)}] {filename}")
            print(f"  -> {preview_name} ({page_label}/{page_count}页, {file_size_kb:.0f}KB)")
            success += 1
        except Exception as e:
            print(f"[{i}/{len(pdf_files)}] {filename} -> 失败: {e}")
            failed += 1

    print(f"\n完成：成功 {success}，失败 {failed}")
    print(f"预览图保存在: {preview_dir}")


if __name__ == "__main__":
    main()
