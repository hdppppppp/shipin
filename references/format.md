# 梧桐小学分镜格式

在仓库根目录的 `stories/` 下新建 UTF-8 文本。文件名为两到四位数字，例如 `09.txt`。第一行单独写片名，后续一行一镜。空行和行首为 `#` 的注释可以跳过。

```text
两块橡皮
开学那天，/我领到了两块橡皮。|yard me.walk.happy girl.run|title=梧桐小学
老师说，每人只能留一块。|class teacher.point|speak=teacher title=开学第一课
多出来的，要交给*同桌*。|seat me.sit girl.sit.shy|pass=me:girl:eraser desk=paper
她把我的名字，/写进了一个本子里。|note 收到橡皮~林小满|kind=sign fx=page
她说，你还欠我一块。|seat me.sit.surprise girl.talk|speak=girl focus=me cam=still gap=0.6
```

## 旁白与字幕

每行用半角竖线分隔，写作 `旁白|画面|参数`。没有参数时可以省略最后一个竖线及其后内容。旁白和画面上的字分开写，只有第一栏会被朗读。

- 旁白用汉字和中文标点。数字写成读法，如“四点十一分”和“三点九”。画面文字可直接用 `３．９`。
- 每镜尽量只承载一个语气或动作，通常 8 到 23 个汉字。用 `/` 切换字幕，把标点放在前段末尾。每段宜 5 到 13 字，去除首尾装饰标点后最多 21 字。斜线本身不会让旁白停顿。
- 用 `*关键词*` 做黄色强调和配音重音。星号在同一段内成对出现。给迟疑、追问、欲言又止留出标点或镜尾停顿。
- 录音时按语义适度合并相邻短句。能取得音素时间时按实际读音切字幕，否则按字数、标点和低音量位置估算。换镜并不一定要另起一整句。

## 画面

场景名在前，后面各项用半角空格隔开。演员按画面从左到右排列。

| 写法 | 用途 |
| --- | --- |
| `class` `hall` `yard` `canteen` `stage` `office` `park` | 教室、走廊、校门、食堂、礼堂、办公室、公园。最多 5 人。可留空镜，用单人近景看反应，用双人镜头做交流。 |
| `seat me.write boy.sleep` | 课桌近景，最多 3 人。用 `desk` 选择桌上物件。 |
| `room raise girl.sit.sad me.raise.happy` | 全班九个座位。先写全班动作，再为个别学生覆盖动作和表情。只写 `room` 默认全班坐着。 |
| `room empty boy.write` | 其余座位空着，只留下指定人物。 |
| `note 月考成绩~第三名` | 道具特写，后面写画面文字，半角 `~` 换行。控制在 4 行、每行 9 字以内。 |

全班座位从后排到前排，每排从左到右。默认 `order=boy,red,girl,violet,fat,mint,me,pink,brown`。更换座次时给出九个不同的角色名，单独覆盖动作的角色必须在表内。相邻镜头需要保持座次时，在每镜写同一个 `order`。

道具特写用 `kind` 选择样式。默认 `note` 为纸条。其他选项有 `exam` 试卷、`sign` 手写签名、`vote` 选票、`cash` 纸币、`black` 小黑板、`flower` 红花、`badge` 金徽章、`list` 横线纸、`meal` 餐盘、`umbrella` 雨伞。签名放在最后一行，字会逐个写出。纯物件可省去说明文字，如 `蓝色的。|note|kind=umbrella`。

## 人物与动作

按 `人物.动作.表情.道具` 写，可从右向左省略。默认站立、神情自然。前缀 `-` 左右翻转，后缀 `+` 佩戴徽章，如 `-boy.hold.shy.broom+`。每个角色在同一镜头出现一次。

- 学生有 `me`（林小满，栗色波浪短发、芥黄条纹衫、藏青背带裤）、`girl`（绿衣双辫）、`boy`（蓝衣）、`fat`、`red`、`mint`、`violet`、`pink`、`brown`、`white`。
- 大人有 `teacher` 老师、`principal` 校长、`cook` 食堂员工、`guard` 保安、`mom` 妈妈。
- 动作可用 `stand sit walk run raise wave point talk read write cry clap sleep shrug back umbrella bag raincoat hold give reach bow nod empty`。其中 `bag` 把书包举到头顶，`hold.neutral.bag` 才是手抱书包。空座位可用 `seat boy.empty|desk=bottle`。
- 表情可用 `neutral happy sad angry shy surprise shut left right worry`。左右看用 `left` 和 `right`。弯腰用 `bow`，点头用 `nod`。
- 手持物件配合 `hold read give reach`。道具有 `paper book bread money mic broom ball bottle bag flower eraser badge folded`。其中 `folded` 为收好的伞，`badge` 为手里的徽章。

## 镜头、交互与音效

参数之间用半角空格，键值之间用半角等号。所有参数均可省略，只在需要时添加。每个镜头单独设置。

| 参数 | 用法 |
| --- | --- |
| `title=班会课` | 黑板、校牌、会场等场景上的短标题，宜 2 至 6 字。 |
| `time=day` | 可选 `day evening night rain`。连续下雨的镜头都写 `rain`，雨声会延续。 |
| `side=normal` `clock=16:10` | 仅限 `class seat room`。教室可选 `normal reverse broken dim fan twofans`，时钟用 24 小时制。 |
| `desk=paper` | 用于 `seat room`。可选 `book red stack paper papers bottle money bag bread flower ball none`。 |
| `bin=right` `board=3` | 垃圾桶可选 `left right`。走廊 `hall` 上的黑板可画 0 至 14 个叉。 |
| `focus=boy label=小明` | 让镜头关注画面内的角色，标注名字时同时给出 `focus`。 |
| `cam=still` | 默认按构图选择。可指定 `still` 固定、`push` 推近或 `pull` 拉远。人物自己仍有动作。 |
| `speak=teacher` | 把配音的口型节奏给同框的某个角色。画面内只有一个 `talk` 时会自动选中。旁白叙述可不指定，手持话筒发言时可显式指定。音色在云端工作流中选择。 |
| `drift=90` | 行走、跑步、雨衣等动作的横向位移，单位为 720 像素宽舞台中的像素。 |
| `pass=boy:me:eraser` | 两人同框时按“递出者、接收者、道具”的次序写，用半角冒号分隔。角色只需写基础站姿或坐姿，递出、伸手、转移和收手由动画完成。 |
| `beat=late_hand` | 显式指定剧情动作，覆盖按旁白词组匹配的动作。与 `pass` 二选一。使用前对照 `scripts/choreography.py` 中的 `_CUES` 和对应角色、位置。 |
| `gap=0.35` | 在自然停顿外，给镜尾额外留出的秒数。不可为负。 |
| `fx=bell` | 可选 `bell tick page chalk ding clap step drop none`。 |

### 复用动作

对照前八集已经拍过的镜头选择动作。改变情节时，同时检查演员、人数和场景，避免遮挡或道具悬空。

```text
小胖等了一会儿，/才慢慢把手抬起来。|seat fat.raise.shy|beat=late_hand desk=none
我听见两声，/椅子跟着晃了晃。|seat fat.sit.surprise|beat=kick fx=step
他递给我半块橡皮。|seat me.sit boy.sit.happy|pass=boy:me:eraser desk=paper
他把刚写好的字，/一点一点擦干净。|note 我会了~我会了~我会了|kind=list beat=erase
老师问，还有谁没听懂？|room sit me.sit.shy fat.sit.shy|beat=silent cam=pull gap=0.7
```

## 文本预检

在仓库根目录运行下列任一命令。预检只读取文本，使用 Python 标准库，不下载模型、不录音、不绘制视频。

```sh
python tools/preflight.py
python tools/preflight.py 01,03
python tools/preflight.py stories/09.txt
```

错误信息包含文件名和行号。预检能检查格式、字幕宽度、角色参数和部分动作条件。实际读音、词典覆盖、说话口型、道具对齐和构图仍需用云端试音、校样与成片确认。
