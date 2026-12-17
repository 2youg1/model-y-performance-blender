# 造型和材料复核

## 取景和补帧

场景 02 采用 1920 × 1080 的原生画幅，24 fps，34 秒。保留横向视场，用相机原始光线渲染上下扩展区。沿 816 帧相机的四边共采样 104,448 条射线，全部落在棚景范围内。最小相机净空约 66.1 mm，近裁剪面的角点到相机最远约 22.1 mm。

| 镜头 | Cycles 实渲数 | 相邻实渲帧间最多补几帧 |
|---|---:|---:|
| 日行灯 | 37 | 2 |
| 前侧整车 | 26 | 4 |
| 前轮 | 54 | 1 |
| 玻璃与后视镜 | 50 | 1 |
| 座椅 | 26 | 1 |
| 驾驶舱 | 38 | 1 |
| 尾灯 | 33 | 2 |
| 后侧整车 | 21 | 4 |
| 收尾 | 28 | 3 |

合计 313 张 Cycles 渲染与 503 张时间补帧。全部镜头首尾均单独渲染。补帧只在镜头内进行，颜色与深度在同一像素网格上计算。旧版[前轮测试](Comparisons/11_Wheel.png)提示在遮挡处增加实渲，因此第 299–306 帧连续渲染。[车窗测试](Comparisons/10_Transmission.png)对比统一使用玻璃深度和估算玻璃后方座椅视差的差别。这两张测试图保留了早期小尺寸预览的记录。

## 车身

在[离线检查器](../Surface_Inspector.html)里先选正侧面和「腰线对比」。粗线适合看走势，缩到 2–3 像素后看中心偏差。选「黑白条纹」并拖动相位，比较机盖、肩部和前后车门上的反射是否连续。再转动条纹方向，观察同一处弯折是否仍然出现。门缝等物理断口应结合实拍判断。

[曲率对比](Comparisons/04_Curvature.png)记录了调整前后的网格反射和截面变化。比较腰线时，检查器的蓝色参考线取自原厂配置器的明暗分界，底图由本项目网格生成。正侧面腰线在同一横坐标上的平均竖向偏差从 1.92 px 降到 0.14 px。该数字只描述 1180 × 520 参考画幅上取样的 489 个位置，不能转换成制造公差。拍摄姿态、轮胎受力和环境反射都会影响读数。检查器记录的是调整阶段，工程保留最终可编辑网格。

## 快银材质

整车材质 `01 / Quicksilver • Layered metallic` 内的 `QUICKSILVER / Film controls` 控制清漆折射率、粗糙度、波纹幅度、金属片特征间距和散射采样比例。上层用折射率 1.51 的介质界面及 GGX 高光，底层用折射后的方向、树脂吸收与分布式金属片响应。散射系数依据通用金属漆数据近似。调节表层折射率不会自动重新拟合底层的系数。

- **整车尺度**　按物体米制坐标计算三档波长的微表面，分别约为 3–30、0.3–3、0.1–0.3 mm。法线和反光随模型、入射方向及观察方向改变。更换环境后无需更换车漆节点。
- **实体清漆**　[Paint_Lab.blend](../Paint_Lab.blend) 场景 01 取尾门徽章附近 33 × 20 mm 曲面，约 19.8 µm 采样间距。形态键默认 1×，该样片高度标准差约 0.583 µm。检查网格时先将 1× 归零，再开 250×。光学对比时恢复 1× 且关闭 250×。
- **颜料截面**　场景 02 为 2.24 × 1.48 mm 试片，假定 50 µm 清漆和 19 µm 底色层。6,893 枚铝片有封闭边缘与单独朝向，平均直径约 16 µm、厚约 1 µm。厚度、浓度和粒径是试验设定。
- **检查结果**　[实体网格与材质法线](Comparisons/05_Surface.png) 和 [Tilt.csv](Relief/Tilt.csv) 用当前显微样件重新测算。切向分量相关系数 0.9980，误差均方根 0.0624 mrad。此值只反映同一组合成高度数据的两种实现。另有[灯带试验](Comparisons/06_OrangePeel.png)和[显微图](../Gallery/Material/)，来自较早的尾门曲面样件。m3_0、m3_1、m3_2 分别显示光顺表面、微起伏网格和材质法线。e3_B 与 e3_C 展示微观底色层。
- **光照**　[Optics](Optics/) 收录六个光源方向及均匀环境下的线性光计算。Direct 表中 target 是连续模型目标，level 关闭波纹与离散金属片，film 开启两者。Peak 记录采样方向峰值变化。它们检验软件实现，不能证明与 Tesla 原漆完全一致。

## 网格、车轮与玻璃

[Mesh.json](Mesh.json) 是对Blender 工程的实际遍历结果。外包络约为 4,795.8 × 1,920.0 × 1,611.0 mm，含后视镜宽约 2,129.0 mm。没有检出零面积面、游离边或一边连接多于两个面的情况。部分饰片和薄壳按开放表面建模，整车并非单一封闭实体。已抽查 5 个滚动与转向组合、7 个后扶手角度。

前后胎参考 255/35R21 和 275/35R21。玻璃按五类厚度和透射目标设置吸收，折射率设为 1.52。[Glazing.csv](Glazing.csv) 比较平行板理论值与 Cycles 平板渲染，在 0°、45°、70°、80° 各测试五类。透射目标是模拟预设，未对原车实物测量。

## 参考和使用范围

- 车型比例与参考线采用 [Tesla Model Y 配置器](https://www.tesla.com/modely/design)，参考轮胎规格见 [Tesla 车主手册](https://www.tesla.com/ownersmanual/modely/en_us/GUID-FDDB10EF-FFA9-46EB-B8CC-03614AE92B6B.html)。[Model Y 交车清单](https://github.com/polymorphic/tesla-model-y-checklist) 用于核对部件类别。
- 尾门和灯具参考 [Henry Man / The Connected](https://henryman.net/2026/07/26/2026-tesla-model-y-performance-review/)。座舱参考 [Car and Driver 内饰图库](https://www.caranddriver.com/photos/g69497279/2026-tesla-model-y-performance-drive-interior-gallery/) 和 [Marc Urbano / Car and Driver](https://www.caranddriver.com/photos/a74295439/2026-tesla-model-y-performance-test-interior-gallery/)。参考图版权归原作者所有。本仓库仅提供原始页面链接，照片未作为贴图、影片画面或检查器背景。
- 光学模型参考 [NIST 金属漆散射数据](https://math.nist.gov/~FHunt/appearance/data.html) 的 532 nm 角向响应。样品与目标车色不同，离开测量角度和波段后仍有不确定性。没有使用原厂配方或扫描资产。
- 内饰微纹理基于 Poly Haven 的 [Fabric Leather 01](https://polyhaven.com/a/fabric_leather_01)、[Leather White](https://polyhaven.com/a/leather_white) 和 [Scuba Suede](https://polyhaven.com/a/scuba_suede) 重建。照明采用 [Overcast Industrial Courtyard](https://polyhaven.com/a/overcast_industrial_courtyard) 与程序生成的棚灯。这些环境和材质源文件按 [CC0](https://polyhaven.com/license) 发布。中控画面、灯光程序和合成配乐随工程提供。
