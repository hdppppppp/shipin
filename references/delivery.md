# 封面与交付目录

视频沿用 1080×1920、60 fps。每集封面分别排版为 1080×1440 的 3:4 竖版和 1440×1080 的 4:3 横版，保留完整人物和校规，不拉伸或裁切已排版的旧封面。两版均由 companion.yml 在 GitHub Actions 绘制。

交付根目录下只设三个分类目录，按相同集号和片名关联：

    视频/08 一把伞.mp4
    封面/08 一把伞 3x4竖版.jpg
    封面/08 一把伞 4x3横版.jpg
    Markdown/08 一把伞.md

school-rules 附件的 index.json 分别记录两张封面的文件名、规格和 SHA-256，以及同集解读的 SHA-256。校样留在暂存区。

    python -B tools/companions.py ARTIFACT --art-only
    python -B tools/companions.py ARTIFACT --dest RELEASE --check-only
    python -B tools/companions.py ARTIFACT --dest RELEASE

整理前先把已核验的正式 MP4 放入 RELEASE/视频。已有不同内容时停止，单独核对后再替换。全部 42 集应为 42 个 MP4、84 个 JPG、42 个 Markdown。清理缓存前重新核对成品编号、摘要和尺寸，只清理明确属于本项目且可重建的文件与已确认的重复副本，保留源码和原始授权素材。
