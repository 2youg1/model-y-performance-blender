# Model Y Performance · Quicksilver

**Blender 4.5 LTS · 焕新版 · 快银金属漆 · 浅灰运动座舱**

> **仅供非商用建模学习。** 这是独立制作的非官方练习项目。Tesla 品牌、标识及原厂设计的相关版权与知识产权归 Tesla, Inc. 所有。项目未经 Tesla 授权或认可。代码沿用 AGPL-3.0，第三方素材适用各自的许可。详见[使用范围](NOTICE.md)。

![快银 Model Y Performance 前侧整车，Cycles 第 798 帧](Gallery/Covers/01_Quicksilver.png)

[四张独立渲染与采样参数](Gallery/README.md) · [后侧整车](Gallery/Covers/02_Afterglow.png) · [前轮](Gallery/Covers/03_Arachnid.png) · [浅灰内饰](Gallery/Covers/04_Upholstery.png)

这个练习从车门上的一道高光开始。沿腰线移动一条棚灯，能看到高光如何越过门缝、绕过后轮眉，再收进尾门。整车工程用来检查这样的曲面过渡，毫米制车漆实验则把同一个问题放大到清漆和铝片的尺度。

## 影片与封面

[下载 34 秒 Demo](Film/Quicksilver_Demo.mp4) · [九镜分镜图](Film/Contact.jpg) · [座舱](Film/Cabin.mp4) · [英雄镜头](Film/Hero.mp4) · [四张原生封面](Gallery/README.md)

全片采用 1920 × 1080、24 fps。313 张 Cycles 实渲图加上 503 张时间补帧，保留原始画面尺寸。玻璃与反射可能有局部噪声或重影。[分镜说明](Film/Shotlist.md)和[帧号清单](Film/Native.json)记录了这些取舍。

## 下载并打开

| 工程 | 建议从这里开始 |
|---|---|
| [整车工程 · 334 MB](Model_Y_Performance.blend) | 在 Blender 4.5 LTS 中打开，第 798 帧按 F12 渲染。工程按 16∶9 输出，上方封面是同机位的宽银幕构图。1 单位为 1 米。 |
| [车漆实验 · 160 MB](Paint_Lab.blend) | 场景 01 观察清漆表面，02 观察底色树脂中 6,893 枚铝片的朝向。1 单位为 1 毫米。 |

两个工程的贴图已打包。点击文件页面的下载按钮获取原件，或安装 [Git LFS](https://git-lfs.com/) 后克隆。下载后可用 [SHA256SUMS](SHA256SUMS) 核对工程。如果拿到的文件只有一百多字节，请在克隆目录运行 `git lfs pull`。

```bash
git lfs install
git clone https://github.com/2youg1/model-y-performance-blender.git
cd model-y-performance-blender
git lfs pull
```

## 三个练习

1. **看一条线，再看整块面。** 下载[离线曲面检查器](Surface_Inspector.html)，用浏览器打开。选正侧面与「腰线对比」，先把描边拖粗，再缩到 2 px 看中心。切到「黑白条纹」，拖动相位，看亮带在哪里突然变窄。可对照[尾部截面](Technical/Comparisons/04_Curvature.png)。
2. **分开看高光和金属颗粒。** 在车漆工程里切换清漆实体网格与放大显示，回到整车调整 `QUICKSILVER / Film controls`。固定机位只移动灯带，观察反光的轮廓与内部亮点怎样变化。[清漆对比图](Technical/Comparisons/06_OrangePeel.png)给出同一块样片的三种做法。
3. **用同一辆车练习灯光与运镜。** 整车的场景 01 有 26 台静帧相机，场景 02 是 24 fps、9 个镜头的 34 秒动画，场景 03 用反射条纹复查车身。三个场景共享网格。选中 `MODEL Y  |  Master`，在自定义属性中试调前轮转向、前排滑轨、后排扶手和车灯。

## 拆开看

| 内容 | 入口 |
|---|---|
| 整车构建与曲面 | [构建脚本](Source/build.py) · [车身](Source/body.py) · [车门](Source/doors.py) · [车窗](Source/fenestration.py) |
| 轮胎与浅灰内饰 | [胎体](Source/pneumatic.py) · [轮组](Source/rolling.py) · [座舱](Source/cabin.py) · [座椅](Source/upholstery.py) |
| 金属漆与光学 | [分层着色器](Source/coating.py) · [微观样件](Source/paintlab.py) · [材料计算](Source/Optics/) |
| 运镜与检查 | [机位](Source/Cinema/dolly.py) · [灯光](Source/Cinema/reel.py) · [构建和出片](Tools/README.md) · [技术记录与来源](Technical/README.md) |

网格共有 1,888 个物体，应用修改器后约 1,223 万面。车身来自公开尺寸与图像的参数化重建。漆面、玻璃和座椅是材质实验，缺少对应实车的原厂 CAD、光谱与显微测量，不能据此判断原车制造公差或涂料配方。
