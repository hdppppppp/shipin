# 封面与交付目录

视频为 1080×1920、9:16、原生 60 fps。每集封面分别排版为 1080×1440 的 3:4 竖版和 1440×1080 的 4:3 横版，保留完整人物与校规，不拉伸或裁切已排版封面生成另一比例。两版由 `companion.yml` 正常绘制，收片后在本地验收。

沿用已有交付根目录，只增加本次指定集号：

```text
视频/43 换一个同意的人.mp4
封面/43 换一个同意的人 3x4竖版.jpg
封面/43 换一个同意的人 4x3横版.jpg
Markdown/43 换一个同意的人.md
```

`school-rules` 附件的 `index.json` 记录两张封面的文件名、规格和 SHA-256，以及解读的摘要。校样、时间表、索引和缩略图留在 `work/` 暂存区。以下命令只读取本次目标集的附件，不用它们重新验收归档集。

```sh
python -B tools/companions.py ARTIFACT --art-only
python -B tools/companions.py ARTIFACT --dest RELEASE --check-only
python -B tools/companions.py ARTIFACT --dest RELEASE
```

先把已核验正式 MP4 放入 `RELEASE/视频`，`--dest` 传交付根目录。已有同名不同内容时停止，单独核对后再按本次授权替换。确认每个目标集都有一个 MP4、两张 JPG 和一份 Markdown，不扫描、重导出或替换第 01—42 集来配齐新集。

清理前确认本次成品及必要记录可用。只删除明确属于本项目且可重建的临时文件和已核验重复副本，保留源码、原始参考及必要验收记录。共享硬链接的成品避免原地改写。
