# 重建与出片

使用工程本身只需 Blender 4.5 LTS。命令在仓库根目录 执行。脚本环境为 Linux x86_64、Python 3.11，Blender Python 模块 4.5.11。快速编码另需 FFmpeg、g++ 和 C++17。对照图排版使用 Noto Sans CJK、DejaVu Sans。

## 逐帧渲染

打开 `Model_Y_Performance.blend`，切到场景 02。将第 1 到 816 帧渲染到默认输出目录。也可以直接用后台命令。混音从首帧对齐，配乐独立存放。

```bash
blender -b Model_Y_Performance.blend -a
python3 Tools/master.py
```

默认场景为 02，帧序列为 `Output/Frames/Y_0001.png` 至 `Y_0816.png`。第二条命令检查是否缺帧，将序列和 `Film/Score.wav` 合成为 `Film/Quicksilver_Master.mp4`。如果目标已存在，命令停止，避免覆盖。输出为 Rec.709 标记的 H.264 审片文件。请保留原始 PNG 供后期使用。

## 脚本环境

```bash
python3.11 -m venv _work/venv
source _work/venv/bin/activate
python -m pip install -r Tools/requirements.txt
export OPENBLAS_NUM_THREADS=1
```

### 检查工程和单张静帧

```bash
python Tools/check_reel.py
python Tools/check_video.py
python Tools/still.py 798 _work/Hero.png --width 1920 --samples 48
python Tools/audit.py Model_Y_Performance.blend _work/Mesh.json
STAGE=1 CAMS=01,07,17 WIDTH=1920 SPP=48 RENDERS=_work python Source/proof.py
SAMPLES=288 REPORT=_work/Glazing.csv python Tools/check_glass.py
OUT=_work/Relief WIDTH=1440 python Source/Optics/inspect_patch.py
```

`check_reel.py` 从两个工程重新读取数据，检查 9 台相机的时间线标记及 816 帧的视向、位置、焦距、光圈、对焦距离和近裁剪面净空。按 16∶9 的相机视场沿每帧四边各取 32 条射线，共检查 104,448 个位置是否超出摄影棚。它还检查贴图、材质槽和驱动器。

`check_video.py` 逐帧解码完整 Demo，检查时间戳、连续重复帧和 8 个切点，再比对摘录和全片。音轨逐秒选取半秒窗口，与 WAV 做互相关对齐并检查真峰值。网格检查遍历车身集合中的网格，分别统计原始几何和应用修改器后的几何，并抽查转向、滚动和后扶手。它无法排除所有零件之间的相交。静帧工具中的 `STAGE=1` 是摄影棚，`STAGE=3` 是条纹检查，均可用相机 01 至 26。

### 由源文件重新生成

```bash
Y_OUT="$PWD/_work/Car.blend" python Source/build.py
LAB_PATH="$PWD/_work/Lab.blend" python Source/paintlab.py
python Source/Cinema/score.py _work/Score.wav
```

程序读取随附的屏幕图、材质图、HDR 光照和拟合系数。只运行以上命令不需要外接模型、研究用照片或原始测量表。重建整车时保留当前进程的默认工作目录。设 `STUDIO_ONLY=1` 可仅构建棚拍场景。工程保存到命令指定的位置，不影响原件。

### 复现快速运镜预览

```bash
python Source/Cinema/sample.py FrameCache
python Tools/cut.py FrameCache _work/Film
python Tools/check_native.py FrameCache _work/Film
```

`sample.py` 读取整车工程，分别渲染 313 张 1920 × 1080 的颜色和深度图，默认每像素 8 次采样。中断后重复执行可跳过已完成的图像对。更改尺寸、采样、材质或场景后，请另建缓存目录。用 `--shot 05A 05B` 可只渲染座舱两段。

`cut.py` 按镜头补齐时间线，生成全片、两个摘录和分镜表，并复核音画。请指定新的输出目录。仅查看一段时可运行 `python Source/Cinema/preview.py FrameCache _work/Seats.mp4 --first 409 --last 528`。输出默认沿用原始画面尺寸，拒绝放大。每个镜头单独计算，禁止跨切点插值。

`check_native.py` 逐对核验原始 PNG 和 EXR 深度图的尺寸、每个机位的首尾帧与最大补帧数，再读取成片、座舱和收尾摘录的分辨率与全部帧的时间戳。通过后在输出目录保存 `Native.json`。

这个流程使用 `Source/Cinema/dolly.py` 中的相机轨迹。手动改过相机后，应直接渲染场景 02，或者将改动同步回脚本再重新构建。

### 曲面检查器

`Surface_Inspector.html` 已内嵌两个阶段的可见法线和描线，浏览器离线可用。`Source/Evidence/Surface/` 提供五个机位的相机标定、Blender 法线采集、八面体方向编码和 HTML 打包程序。独立采集当前版本可以运行以下命令。

```bash
python Source/Evidence/Surface/capture.py Model_Y_Performance.blend _work now
python Source/Evidence/Surface/codec.py _work/field now
```

打包双版本对照还涉及另一版的法线场和参考曲线。交付目录只保留定稿工程，旧版几何和实验缓存不随附。对照图脚本需要对应的研发输入图像。它们与整车、影片构建相互独立。
