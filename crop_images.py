import os
from PIL import Image

RATIO_CHOICES = {
    '1': (2, '1/2 (2等分)'),
    '2': (3, '1/3 (3等分)'),
    '3': (4, '1/4 (4等分)'),
}

def crop_image(image_path, parts, segment, axis='horizontal', output_dir=None):
    """裁剪图片，保留第 segment 段（从1开始计数）

    Args:
        parts: 将图片等分为 parts 份
        segment: 保留第几段（1~parts）
        axis: 'horizontal' 水平等分 / 'vertical' 垂直等分
    """
    img = Image.open(image_path)
    width, height = img.size

    if axis == 'horizontal':
        seg_width = width // parts
        left = (segment - 1) * seg_width
        crop_box = (left, 0, left + seg_width, height)
    else:
        seg_height = height // parts
        top = (segment - 1) * seg_height
        crop_box = (0, top, width, top + seg_height)

    cropped_img = img.crop(crop_box)

    if output_dir is None:
        output_dir = 'cropped'
    os.makedirs(output_dir, exist_ok=True)

    filename = os.path.basename(image_path)
    name, ext = os.path.splitext(filename)
    output_path = os.path.join(output_dir, f"{name}_crop{ext}")
    cropped_img.save(output_path)
    print(f"已裁剪: {filename} -> {output_path}")

def batch_crop(image_dir, parts, segment, axis='horizontal', output_dir=None):
    for filename in os.listdir(image_dir):
        if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
            image_path = os.path.join(image_dir, filename)
            crop_image(image_path, parts, segment, axis, output_dir)

def prompt_choice(prompt, choices):
    while True:
        print(prompt)
        for key, desc in choices.items():
            print(f"  {key}. {desc}")
        choice = input("请选择: ").strip()
        if choice in choices:
            return choice
        print("无效选择，请重新输入。\n")

if __name__ == '__main__':
    print("=" * 40)
    print("  图片裁剪工具")
    print("=" * 40)

    path = input("\n请输入图片文件或目录路径: ").strip().strip('"')
    if not os.path.exists(path):
        print(f"路径不存在: {path}")
        exit(1)

    # 选择等分方式
    ratio_key = prompt_choice(
        "\n请选择等分方式:",
        {'1': '1/2 (2等分)', '2': '1/3 (3等分)', '3': '1/4 (4等分)'},
    )
    parts = RATIO_CHOICES[ratio_key][0]

    # 选择方向
    axis_key = prompt_choice(
        "\n请选择等分方向:",
        {'1': '水平等分（左右分段）', '2': '垂直等分（上下分段）'},
    )
    axis = 'horizontal' if axis_key == '1' else 'vertical'

    # 选择保留第几段
    segment_choices = {str(i): f'第 {i} 段' for i in range(1, parts + 1)}
    direction_label = "从左到右" if axis == 'horizontal' else "从上到下"
    segment_key = prompt_choice(
        f"\n请选择保留第几段（{direction_label}）:",
        segment_choices,
    )
    segment = int(segment_key)

    output_dir = input("\n请输入输出目录 (直接回车默认为 cropped): ").strip().strip('"') or 'cropped'

    print()
    if os.path.isfile(path):
        crop_image(path, parts, segment, axis, output_dir)
        print("裁剪完成！")
    elif os.path.isdir(path):
        batch_crop(path, parts, segment, axis, output_dir)
        print("批量裁剪完成！")
