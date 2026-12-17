# Model Y Performance · Quicksilver

**Blender 4.5 LTS · 焕新版 · 快银金属漆 · 浅灰运动座舱**

> **仅供非商用建模学习。** 这是独立制作的非官方练习项目。Tesla 品牌、标识及原厂设计的相关版权与知识产权归 Tesla, Inc. 所有。项目未经 Tesla 授权或认可。代码沿用 AGPL-3.0，第三方素材适用各自的许可。详见[使用范围](NOTICE.md)。

![快银 Model Y Performance 前侧整车，Cycles 第 798 帧](Gallery/Quicksilver.png)

这个练习从车门上的一道高光开始。沿腰线移动一条棚灯，能看到高光如何越过门缝、绕过后轮眉，再收进尾门。整车工程用来检查这样的曲面过渡，毫米制车漆实验则把同一个问题放大到清漆和铝片的尺度。

## 下载并打开

| 工程 | 建议从这里开始 |
|---|---|
| [整车工程 · 334 MB](Model_Y_Performance.blend) | 在 Blender 4.5 LTS 中打开，第 798 帧按 F12 渲染。1 单位为 1 米。 |
| [车漆实验 · 160 MB](Paint_Lab.blend) | 场景 01 观察清漆表面，02 观察底色树脂中 6,893 枚铝片的朝向。1 单位为 1 毫米。 |

两个工程的贴图已打包。点击文件页面的下载按钮获取原件，或安装 [Git LFS](https://git-lfs.com/) 后克隆。下载后可用 [SHA256SUMS](SHA256SUMS) 核对工程。如果拿到的文件只有一百多字节，请在克隆目录运行 `git lfs pull`。

```bash
git lfs install
git clone https://github.com/2youg1/model-y-performance-blender.git
cd model-y-performance-blender
git lfs pull
```
