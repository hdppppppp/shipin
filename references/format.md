# 分镜文件

UTF-8 纯文本 stories/01.txt，第一行单独写片名。后续每行一镜，半角竖线分隔，结构为 旁白|画面|可选参数 。一句一个完整语气，通常 8 到 23 个汉字，不加引号，不要空格。标点保留，超过 14 字用 / 手动断字幕，每段最好 5 到 13 字，标点紧跟前段。数字读法用汉字。用一对 * 包裹要高亮的词，单段字幕不要跨 / 。例子

```
举手
我们学校有个*奇怪的规定*。|yard me.walk boy.run red.walk|title=实验小学
每节课快结束时，/老师都会问一句。|class teacher.talk|title=数学课
大家都听懂了吗？|room raise fat.sit.sad|focus=fat label=小胖
谁也没举手。|room sit|time=evening gap=1
```

画面字段分以下几种，空格分开。

* `class` `hall` `yard` `canteen` `stage` 加 1 到 5 个角色，从左到右排列。1 为较近特写，2 为双人，3 及以上群像。hall 走廊有公示栏，yard 校园外景。示例 `canteen girl.hold.shy.mic boy.point.happy`。
* `seat` 加 1 到 3 个坐在课桌后的角色，背景教室。例如 `seat me.write boy.sleep`。
* `room` 加全班动作，再加任选角色覆盖，如 `room raise girl.sit.sad me.raise.happy`。3×3 九个座位，从后排到前排，默认依次为 boy red girl / violet fat mint / me pink brown，可用 order 自定义。所有人默认面向镜头。
* `note` 加特写上的字，木纹桌上一张纸。如 `note 班级公约~禁止迟到`。用 ~ 换行，每行最多 9 字，最多 4 行。可选 kind=exam（试卷）/sign（签名）/vote（选票）/cash（纸币）/black（小黑板）/flower（红花）/badge（金徽章）/list（带横线纸）/meal（餐盘）/umbrella（画伞）或不指定（纸条）。图物类尽量短小。sign 最后一行手写显现。
* 角色写成 `人物.动作.表情.道具`，可从右往左省略，例 `boy.hold.sad.money`。人物有 me（黄衣冲天发，旁白）、girl（绿衣）、boy（蓝衣）、fat、red、mint、violet、pink、brown、white、teacher（女教师）、guard（大人）。动作 stand walk run raise read write point cry clap sleep hold shrug talk back umbrella raincoat bag wave sit empty（座位空置）。表情 neutral happy sad angry shy surprise shut left right。只有 hold 和 read 可以拿道具 paper book bread money mic broom ball bottle bag flower。人物前加 - 表示左右翻转，如 -boy.point，后加 + 戴徽章，如 boy.hold.sad.broom+。
* 参数按空格分隔，自由组合。title=我们班（黑板、校门、会场上的字，宜 2 到 6 字），time=day/evening/night/rain，side=normal/reverse/broken/fan/twofans/dim 教室方向或设施，clock=16:10，focus=me 选中某个角色推近镜头，label=小雨（与 focus 一起用，人物头顶标注），order=boy,red,girl,violet,fat,mint,me,pink,brown，desk=book/paper/papers/red/none/bottle/flower/money/ball/bag/bread，gap=0.6（额外停顿秒），fx=bell/tick/page/chalk/ding/clap/step/drop，下雨自动加雨声，bin=left/right（加垃圾桶）。
