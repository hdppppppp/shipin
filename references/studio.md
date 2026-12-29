# 云端制作与本地收片

命令在 Git 工作副本根目录运行。示例集号 `43`、目录及运行编号均按本次任务替换。第 01—42 集归档；所有步骤仅选择用户本次指定的新集或明确返修集，不用 `all` 或默认选集。先本地运行 `tools/preflight.py 43` 和 `scripts/editions.py 43`，推送相关制作文件。云端配音、绘制、混音、编码并输出时间表、摘要和校样；不重复运行预检、全片解码或音量检测，也不另设云端验收构建。

## 工作流与音色

| 用途 | 选择 | 工作流 |
| --- | --- | --- |
| 本系列已授权旁白 | `--studio` | `studio.yml` / ZipVoice；仅原仓库所有者在 `hdppppppp/shipin` 的 `main` 分支触发和重跑 |
| 用户指定内置音色，或无参考人声授权 | 不加 `--studio` | `campus.yml` / Kokoro，默认编号 59；其他已配置仓库可用 `--repo OWNER/REPO --ref BRANCH` |

沿用已有授权声音与用途，保留 `campus-voice` 环境及其保护。样本人声与转写只在运行器临时处理，不查看或打印密钥，不写入源码、缓存、日志和附件。环境保护不改变公开仓库成品附件的可见性；仅获准私密处理的素材不用此公开流程。授权或配置有缺口时先完成编剧和本地预检，如实说明，不把换声校样交作指定音色正式版。

```sh
python -B tools/cloud.py 43 --studio --mode render --dry-run -o ../runs/check
python -B tools/cloud.py 43 --studio --mode render --speed 1.0 --steps 4 --proof-dir ../runs/review -o ../../outputs/视频
```

`--dry-run` 核对本地分镜、制片代码和远程版本，不触发构建。只有实际需要解决读音或开场问题时才单独运行 `--mode sample` 或 `--mode preview`，不把它们固定加在每次正式制作前。`sample` 为前六镜与末两镜的拼接试音，`preview` 为开头八镜，需收到独立暂存目录；只有 `render` 是完整正式片。授权流程附件保留 3 天。基准语速 1.0、步数 4；支持语速 0.5 至 1.75、步数 4/8/12，先调句子和停顿再考虑合成参数。

内置音色流程支持 `audition` 多音色试听、`voice` 整集混音、`proof` 每镜单帧校样与 `render` 正式片。它与授权参考人声不同，附件保留 14 天。两种制片均按集并行，实际并发受运行器限制；不要为新集添加归档集来组成批次。

## 复用与中断恢复

授权正式渲染默认 `--reuse-run auto`。仅改画面时复用同集匹配旁白和时间表；也可用 `--reuse-run RUN_ID` 指定同集已验收且附件有效的正式运行。保留来源、配音参数、分镜、SHA-256 和时间表的必要核对，这属于复用完整性检查。手动指定不匹配时停止查差异；自动查找失效或过期时正常制作。需要重新合成才用 `--reuse-run fresh`，不靠重试覆盖版本问题。

`verified film` 表示复用了完整匹配成片，`verified mix` 表示复制旧片 AAC 音轨再绘画面，均不代表已经完成本次本地主观审片。`media.json` 的 `reused_film_run`、`render_revision`、`mix_run` 记录来源。声音配置变更时递增 `CAMPUS_VOICE_EDITION`；旧版无音轨摘要只可在明确知道来源及同分镜、首版授权配置、语速 1.0、步数 4 时指定复用。30 fps 旧片只有在用户明确返修时才处理，重绘到 60 fps 不复制画面帧。

触发后记录运行编号、提交与模式。若触发结果不明确，先查 `gh run list -R hdppppppp/shipin -w studio.yml` 的标题、分支和提交，不重复发送 dispatch。下载中断用既有运行恢复，不重新渲染。

```sh
gh run view RUN_ID -R hdppppppp/shipin --json displayTitle,headSha,status,conclusion,jobs
python -B tools/receive.py RUN_ID --episodes 43 --check-mode render --expected-speaker authorized-zipvoice --proof-dir ../runs/review -o ../../outputs/视频
```

只下载本次成功的目标集。`receive.py` 按 `media.json` 核对片名、大小、SHA-256；`--check-mode render` 同时核对本地分镜、首句、镜数、字幕与时长，新片默认 60 fps。预览使用 `--check-mode preview`。相同文件跳过，同名不同内容保留旧文件，换独立暂存目录核对后再替换。不要省略 `--episodes`。

## 本地验收

收片后按[动作和镜头验收](shot-review.md)运行 `audit_media.py`，本地一次完整解码并测量音量，保留 JSON 记录。核实 `media.json` 的音色、分镜摘要和版本，授权旁白应为 `authorized-zipvoice`。新流程的 `volume=null`、`acceptance=local_pending` 说明该记录不宣称本地验收已完成。

先看 `opening.jpg` 和 `proof.jpg` 的全部镜头，再从实际 MP4 连续抽查关键动作及切点。第 N 镜起点为前 N−1 镜 `frames` 总和除以实际 fps；`start/end/breaks` 为镜内帧位置。修改旁白后听该段与前后各一句，画面重绘后核对混音和时间表。完整解码、校样、抽帧及主观试听分别记录；不能实际完成的检查如实说明。

## 双比例封面与解读

用对应提交和明确集号启动封面工作流，可与视频制作并行。只改插画或解读时可单独运行。

```sh
gh workflow run companion.yml -R hdppppppp/shipin --ref main -f episode=43
gh run view ART_ID -R hdppppppp/shipin --json displayTitle,headSha,status,conclusion
gh run download ART_ID -R hdppppppp/shipin -n school-rules -D ../runs/art-43
python -B tools/companions.py ../runs/art-43 --dest ../../outputs --check-only
python -B tools/companions.py ../runs/art-43 --dest ../../outputs
```

等本次运行成功后下载到新的暂存目录。附件保留 7 天，包含 `index.json`、两种 `contact-*.jpg`、两张逐集 JPG 和 Markdown。先看两版小图和原图，再通读解读。`companions.py` 在本地核对文案、尺寸、配套摘要，并要求交付根目录的 `视频/` 已有同名 MP4；只检查本次附件列出的集。详见[交付目录](delivery.md)。不为生成播放清单或旁白手册重新导出归档故事。
