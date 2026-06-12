# PDF 预览图工具集

## 项目背景

管理大量 PDF 文件时，仅靠文件名难以快速定位所需资料。本工具集通过批量导出 PDF 预览图，使用户可以在一览表（如电子表格、看板等）中添加预览图列，实现一表速查、直观管理。

批量将 PDF 转为预览图，支持裁剪和文件名清理。

## 前置依赖

```bash
pip install Pillow PyMuPDF
```

## 目录结构

```
pdf_pic/
├── pdf/                  ← 放入原始 PDF 文件
├── preview/              ← 生成的预览图（自动创建）
├── cropped/              ← 裁剪后的图片（自动创建）
├── generate_preview.py   ← 工具①：PDF 预览图生成
├── crop_images.py        ← 工具②：图片裁剪
└── rename_clean.py       ← 工具③：文件名清理
```

## 工具说明

### ① generate_preview.py — PDF 预览图生成

批量提取 PDF 指定页渲染为 PNG 图片。

```bash
python generate_preview.py
```

**交互流程**：

1. 自动扫描 `pdf/` 目录下的所有 PDF
2. 选择导出第 1 页或第 2 页作为预览图
3. 输出到 `preview/` 目录

**输出命名规则**：

| 场景 | 文件名示例 |
|------|-----------|
| 导出第1页 | `产品手册_共32页.png` |
| 导出第2页 | `产品手册_P2_共32页.png` |

---

### ② crop_images.py — 图片裁剪

将图片等分为 2/3/4 份，保留指定段。

```bash
python crop_images.py
```

**交互流程**：

1. 输入图片文件路径或目录路径
2. 选择等分方式：2等分 / 3等分 / 4等分
3. 选择方向：水平等分（左右切） / 垂直等分（上下切）
4. 选择保留第几段（从左到右 / 从上到下编号）
5. 输入输出目录（默认 `cropped`）

**示例**：一张 1200×800 的图，选择 3等分 + 水平 + 第2段 → 输出 400×800 的中间部分

**支持批量**：输入目录路径时，自动处理目录下所有 png/jpg/jpeg 文件

---

### ③ rename_clean.py — 文件名清理

去除预览图文件名中的后缀，使其与原始 PDF 文件名一致。

```bash
python rename_clean.py              # 清理 preview/ 目录
python rename_clean.py cropped      # 清理指定目录
```

**清理规则**（自动去除以下后缀）：

| 原文件名 | 清理后 |
|----------|--------|
| `产品手册_共32页.png` | `产品手册.png` |
| `产品手册_P2_共32页.png` | `产品手册.png` |
| `产品手册_共32页_crop.png` | `产品手册.png` |
| `产品手册_P2_共32页_crop.png` | `产品手册.png` |

**安全机制**：执行前展示预览，需确认才会重命名；目标文件已存在时自动跳过

---

## 人工干预环节

工具集只完成机械化的批量操作，以下环节需要人工判断和处理：

### 1. 检查预览图是否需要导出第二页

批量导出第一页后，需人工浏览 `preview/` 目录，检查是否有 PDF 的首页不适合作为预览图（如首页是封面、空白页、版权声明等）。对需要第二页的 PDF：

```bash
# 再次运行，选择导出第2页
python generate_preview.py
#    → 选择 [2] 第2页
# 此时第2页预览图会与第1页并存，文件名带 _P2 区分
# 手动删除不需要的第1页预览图，保留第2页版本
```

### 2. 判断哪些预览图需要裁剪

浏览 `preview/` 目录，识别需要裁剪的情况，例如：
- 预览图包含多余的白边、水印区域
- 只需要展示图片的某一部分（如左半部分内容、上半部分封面）
- 多页拼接的预览图只需保留其中一段

裁剪工具不支持"同目录部分文件裁剪"，需按以下方式处理：

```bash
# 方式一：将需要裁剪的图片移到单独目录，批量处理
mkdir preview_to_crop
# 手动将需要裁剪的图片复制/移动到 preview_to_crop/
python crop_images.py
#    → 输入路径: preview_to_crop

# 方式二：逐张处理
python crop_images.py
#    → 输入路径: preview/某张图.png
```

### 3. 确认文件名清理结果

`rename_clean.py` 执行前会展示所有重命名预览，需人工确认：
- 检查是否有不同文件清理后变成同名（工具会提示冲突）
- 确认清理后的文件名符合预期

---

## 典型工作流

### 场景A：只需生成预览图（不裁剪）

```bash
# 1. 将 PDF 放入 pdf/ 目录
# 2. 生成预览图
python generate_preview.py
# 3. 清理文件名
python rename_clean.py
```

### 场景B：生成预览图 + 裁剪

```bash
# 1. 将 PDF 放入 pdf/ 目录
# 2. 生成预览图
python generate_preview.py
# 3. 裁剪预览图（输入 preview 目录）
python crop_images.py
#    → 输入路径: preview
#    → 输出目录: cropped（或自定义）
# 4. 清理裁剪后的文件名
python rename_clean.py cropped
```

### 场景C：只裁剪单张图片

```bash
python crop_images.py
#    → 输入路径: preview/某张图.png
#    → 按提示选择裁剪参数
```
