# 梧桐小学分镜格式

在仓库根目录的 `stories/` 下新建 UTF-8 文本，例如 `43.txt`。集号用两到四位数字，从 `01` 起，同一个数只用一种写法。第一行单独写 1 到 32 字的片名，供文件名和目录使用。之后一行一镜，跳过空行和以 `#` 开头的行。以下为[《试音》](writing.md)的开头片段。

```text
试音
我们学校有一个规矩。|yard me.walk.happy boy.run|fx=bell
播过一回校广播的同学，/才能报名当*播音员*。|notice me.read.neutral.paper boy.stand|focus=me
我把招新通知念了十七遍。|seat me.read.happy.paper|desk=none
第十八遍，/终于用上了学校的话筒。|office me.hold.happy.mic girl.stand|title=广播站 focus=me
```

## 旁白与字幕

每行用半角竖线分隔，写作 `旁白|画面|参数`。无参数时可省略最后一栏和分隔线。只有第一栏被朗读。第一镜必须独立写 `我们学校有一个规矩。`，保留“一”和句号，不切字幕、不加星号。下一镜再讲具体规矩。

- 数字写成读法，如“四点十一分”和“三点九”。画面内文字可以用数字。
- 一镜通常承载一个语气或动作。用 `/` 换字幕，每段宜 5 到 13 字，去除首尾装饰标点后最多 21 字。标点放在前段末尾。斜线本身不会让旁白停顿。
- 用 `*关键词*` 做黄色强调，两颗星须在同一字幕段。内置音色会为标记词增加少量响度，ZipVoice 读法仍取决于句子上下文。若听到词中断开或读音错，先调整句子和标点，再调 `gap` 或语速。
- 两个短句可以跨镜共享一次朗读。引擎在有合适断点时拆成两镜。试听时要听前后两镜，避免只修孤立的一句。

## 画面

场景名在前，后面各项用空格隔开。演员按画面从左到右排列。

| 场景 | 用法 |
| --- | --- |
| `class hall yard office stage` | 教室、走廊、校门、办公室、礼堂。 |
| `canteen lunch library clinic stairs` | 食堂、打饭窗口、图书室、医务室、楼梯。 |
| `park track grove stop shop crossing notice campus` | 公园、操场、小树林、候车亭、小卖部、路口、公告栏、教学楼全景。 |
| `home bedroom kitchen blocks noodle` | 家里、卧室、厨房、住家楼外、面馆。 |
| `seat me.write boy.sleep` | 课桌近景。最多三人，`desk` 选择桌上物件。 |
| `room raise girl.sit.sad me.raise.happy` | 全班九个座位。先写全班动作，再覆写个别角色。只写 `room` 默认全班坐着。 |
| `room empty boy.write` | 其余座位空着，只留下指定人物。 |
| `note 月考成绩~第三名` | 道具特写。半角 `~` 换行，最多四行，每行不超过九字。 |

普通场景最多五人，可留空镜。全班座位从后排到前排，每排从左到右。默认 `order=boy,red,girl,violet,fat,mint,me,pink,brown`。更换座次时填九个不同角色，覆写动作的角色必须在表内。需要持续相同座次的镜头都写同一个 `order`。

`kind` 仅用于 `note`。默认是纸条，也可选 `exam sign vote cash black flower badge list meal umbrella`。签名放在 `kind=sign` 的最后一行，字会逐个写出。纯物件特写可用 `kind=umbrella`、`flower`、`badge`、`meal` 或 `cash` 省略画面文字，例如 `蓝色的。|note|kind=umbrella`。

## 人物与动作

用 `人物.动作.表情.道具`，可从右向左省略。默认站立、神情自然。前缀 `-` 左右翻转，后缀 `+` 佩戴徽章。每个角色在同一镜头只出现一次。完整人物表见 `scripts/puppets.py` 的 `CAST`。

- 学生有 `me`（林小满，栗色波浪短发、芥黄条纹衫、藏青背带裤）、`girl`（绿衣双辫）、`boy`（蓝衣）、`fat red mint violet pink brown white`。
- 大人有 `teacher principal cook guard mom dad uncle aunt nan gran`。续写时明确身份，再用造型和名字稳定区分。
- 动作可选 `stand sit walk run raise wave point talk read write cry clap sleep shrug back umbrella bag raincoat hold give reach bow nod empty`。`bag` 是头顶书包，手抱书包用 `hold.neutral.bag`。空座位可用 `seat boy.empty|desk=bottle`。
- 表情可选 `neutral happy sad angry shy surprise shut left right worry`。
- 手持道具配合 `hold read give reach`，可选 `paper book bread money mic broom ball bottle bag flower eraser badge folded mop pencil`。`folded` 是收好的伞，`badge` 是手里的徽章。

## 镜头、交互与音效

参数之间用空格，写法为 `键=值`。只添需要的参数，各镜独立设置。

| 参数 | 用法 |
| --- | --- |
| `title=班会课` | 用于剧情所需的黑板、门牌等场景文字，宜 2 至 6 字。首镜省略。全片不加系列校名、片名或集号。 |
| `time=day` | 可选 `day evening night rain`。连续雨景均写 `rain` 以延续雨声。 |
| `side=normal` `clock=16:10` | 教室限 `class seat room`。教室可选 `normal reverse broken dim fan twofans`，时钟用 24 小时制。 |
| `desk=paper` | 用于 `seat room`。可选 `book red stack paper papers bottle money bag bread flower ball none`。 |
| `bin=right` `board=3` | 垃圾桶可选 `left right`，`board` 在 `hall` 的小黑板上画 0 至 14 个叉。 |
| `focus=boy label=小明` | 关注画面内某个角色。标注名字时同时给出 `focus`。 |
| `cam=still` | `still` 固定，`push` 推近，`pull` 拉远。普通场景也支持 `wide` 远景、`close` 单人近景、`follow` 跟拍。跟拍需写 `focus`。 |
| `speak=teacher` | 把配音的口型节奏给同框角色。仅有一人用 `talk` 时自动选中。画外声音期间，画内听众保持自然的听讲动作。 |
| `drift=90` | 行走、跑步、打伞等动作的横向位移，以 720 像素舞台宽度为基准。 |
| `pass=boy:me:eraser` | 两人同框，按“递出者、接收者、道具”次序填写。角色可写基础站姿或坐姿，交接由动画完成。 |
| `beat=late_hand` | 显式选用剧情动作，覆盖自动匹配。参考 `scripts/choreography.py` 的 `_CUES`、`_TRADES` 及相应的角色位置。与 `pass` 二选一。 |
| `gap=0.35` | 在自然停顿外额外添加的镜尾秒数，不可为负。 |
| `fx=bell` | 可选 `bell tick page chalk ding clap step drop none`，音效从镜头开头触发。 |
| `lights=late` | 仅用于 `campus`，可选 `normal late dark early study`。 |
| `memory=rain` | 需要雨中独自打伞的 `me.umbrella`。按第 8 集已有镜头使用。 |

### 专属镜头

纸感和造型可复用，决定情节的动作应专门设计。用 `cut=custom_name` 绘制无法靠通用动作表达的转折，例如《儿童画》里晾衣服鼓成小帆船的过程。命名用小写英文开头，后接小写英文字母、数字或下划线，最长 32 字符。

- `scripts/plates.py` 负责按集号分配绘制模块。`09` 至 `16` 对应 `acts09.py`，其余通常每八集一个模块。第 33 集与第 34 集分别使用 `acts33.py` 和 `card34.py`。`35` 至 `40` 使用现有的 `family35.py`、`family37.py`、`family39.py`。第 41、42 集使用 `scripts/acts41.py`；第 43 集单独使用 `scripts/acts43.py`。通用人物控制见 `scripts/stage41.py`。新集先查分流，不默认沿用第 43 集动作。新增专属动作前先读[动作和镜头验收](shot-review.md)。
- 模块公开字面量 `CUTS = {...}` 和 `paint(im, shot, t, u)`，可沿用 `scripts/acts09.py` 的接口。预检用 AST 读取 `CUTS`，不要用动态表达式生成。若改集号分流规则，同时改 `tools/preflight.py` 的 `cut_names`。
- 第44、45集分别使用 `scripts/acts44.py`、`scripts/acts45.py`，共用新集的 `scripts/stage44.py`；封面由 `covers41.py` 转到 `covers44.py`。这两集不走 `acts41.py` 的默认分组。
- `im` 为 720×1280 RGBA 舞台，`t` 是镜内秒数，`u` 是 0 至 1 的镜内进度。帧须能独立绘制。基础场景和角色先画出，之后运行 `cut`，最后统一应用相机变换、纸张颗粒和字幕。要替换整个构图，可先铺新场景。动作需要口型时读 `shot["voice"]`。
- 字幕叠在舞台 `y=918` 至 `1022`。留出字幕区域，远景时注意脸与重点道具别躲到字幕下面。校样后看片头、动作交接与镜尾，确认镜头推进后仍然看得清。背景、动作或道具若超出现有词表，更新相应绘制、预检与分镜说明。

## 逐集插画

每八集共用一个 `scripts/coversNN.py`，取该组首集编号。第 41 至 48 集入口为 `scripts/covers41.py`，其中第 43 集分流到 `scripts/covers43.py`；下一组为 `covers49.py`。参照 `scripts/covers33.py` 的 `paint(im, n)`，按整数集号 `n` 分配独立构图。封面与动画分别绘制，新增 `acts41.py` 不会自动生成封面。

- 在传入的 720×680 透明 RGBA 图层上直接作画。四周留空，主体可见区域宽至少 290 像素、高至少 270 像素。保留头发、手指、脚和关键物件的完整轮廓。让孩子的姿势与视线把观众引到决定资格或结果的物件上。
- `scripts/posters.py` 根据非透明区域缩放、居中并加阴影，统一绘制背景和文字，分别排版输出 1080×1440 的 3:4 竖版及 1440×1080 的 4:3 横版 JPG，不裁切已排版的封面生成另一比例。图层内不画标题、标语、印章或额外文字。校规取自[同集 JSON](writing.md#封面文字与现实解读)。
- 先用 `contact-*.jpg` 在小图上看本集校规和插画能否互相解释，再放大原图看纸张折痕、手握道具、人物比例和遮挡。涉及天平、名次、票数、座位时，逐项对照分镜核实方向、数量和归属。

## 文本预检

```sh
python -B tools/preflight.py 43
python -B tools/preflight.py stories/43.txt
python -B scripts/editions.py 43
```

所有命令明确传入本次目标集号，不用默认选集或 `all`。第 01—42 集保持归档。两项预检只需要 Python 标准库。`preflight.py` 给出分镜语法错误所在的文件和行号。`editions.py` 校验首句和同集 JSON，附加 `-o ../runs/notes` 可导出 Markdown 草稿。两者都不绘制图像，收片后仍需在本地用实际校样和成片检查读音、口型、手部接触和画面遮挡。
