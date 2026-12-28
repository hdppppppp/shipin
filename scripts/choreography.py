"""Scene-specific blocking for the Wutong school stories.

All motion is a pure function of the current frame, so a proof sheet can seek
straight to the middle of a scene. Feet and prop grips use 720 × 1280 units.
Use pass=sender:receiver:item for a new two-person hand-off. beat=... can
override a narration cue when rewriting an episode or staging a new story.
"""
from functools import lru_cache
from math import cos, sin, pi, tau
from PIL import Image, ImageDraw
from typing import NamedTuple


def _ramp(u, a, b):
    return min(1., max(0., (u-a)/(b-a)))


def _ease(u, a=0, b=1):
    f = _ramp(u, a, b)
    return f*f*(3-2*f)


def _arc(u, a, b):
    f = _ramp(u, a, b)
    return 4*f*(1-f)


# Use narrative events, not shot indices: inserts may be added or moved.
_CUES = {
    '才听了两分钟': 'recording', '交完纸条，他还不放心': 'uneasy',
    '他小声说，我也有件事': 'confession', '今天刚转来的那个新同学': 'news',
    '他就会了': 'understood', '终于举起手': 'late_hand',
    '小胖的两只手': 'hesitate', '踢了踢': 'kick',
    '就写了两个字': 'insult', '大家都听……': 'early_hand',
    '第一个举起了手': 'trained', '四十只手': 'chorus',
    '偷偷看了一眼': 'peek', '卷子去找老师': 'visit',
    '试卷一摔': 'slam', '看了看小胖': 'look_right',
    '小胖也看了看我': 'look_left', '谁都没有举手': 'silent',
    '五朵花全是他的': 'five', '我就盯着墙上的钟': 'watch',
    '拿橡皮擦掉': 'erase', '等别人先走': 'waiting',
    '谁也没动': 'frozen', '保安叔叔进来了': 'guard',
    '一起迈了出去': 'exit', '每人一朵小红花': 'reward',
    '老师想了想': 'consider', '贴了张新通知': 'notice',
    '全班就得换一次座位': 'change_seats', '一皱眉头': 'concern',
    '后来我都不爱跟他玩': 'left_out', '桌椅转个向': 'turn',
    '那盏灯真的坏了': 'light', '黑板也真的反光': 'glare',
    '前面的同学一坐直': 'obstruct', '抄成了三十九': 'decimal',
    '老师指了指阿远': 'example',
    '她说得太轻了': 'too_quiet', '队伍最后的人': 'echo',
    '拿着水壶': 'mimic', '趴在桌上睡觉': 'sleep',
    '我到晚上都不饿': 'hungry', '水壶忘在教室': 'remember',
    '我推开门': 'door', '掰下一小块': 'crumbs',
    '把手背了过去': 'hide', '轻轻把门': 'leave',
    '拍得，比谁都响': 'applause', '热得像蒸笼': 'heat',
    '我就坐在风扇底下': 'breeze', '右边的窗户破了': 'crack',
    '就往里灌': 'shelter', '我抽到了右边': 'swap',
    '连字都洇开了': 'ink', '要求重新投票': 'protest',
    '头一个举手反对': 'veto', '愣了一会儿': 'pause',
    '又往电风扇': 'move_left', '才坐到这边来': 'comfort',
    '两个人的地': 'sweep', '找他的人越来越多': 'crowd',
    '小安连教室门': 'buried', '那人指了指他的胸口': 'point',
    '小安凑过来': 'whisper', '可刚提起笔': 'pencil',
    '我答应了': 'promise', '他也假装没看见': 'ignore',
    '摘下了他的徽章': 'unpin', '我以为他会哭': 'relief',
    '第一个冲了出去': 'dash', '笑得那么开心': 'free',
    '画一个叉': 'cross', '我们离春游': 'cross',
    '校门口堵小杰': 'surround', '每去一趟办公室': 'office',
    '掏出了五块钱': 'offer', '每人发了一瓶饮料': 'drinks',
    '他们抢的是': 'surround', '我捂着脸': 'approach',
    '我又看见了那块': 'stop', '在门口站了一会儿': 'turn_back',
    '还算不算数': 'cash', '袜子每天都能拧': 'socks',
    '妈妈气得': 'mother', '整整两个星期': 'calendar',
    '我故意走得很慢': 'slow', '从我身边跑过去': 'pass_by',
    '高兴得跳了': 'jump', '炸开了锅': 'debate',
    '拿出一张联名反对书': 'petition', '我接过笔': 'signature',
    '他们一天都不用淋': 'final_rain',
}
_TRADES = {
    '掰了一半给我': 'boy:me:eraser',
    '直接把空水壶': 'red:boy:bottle',
    '也塞给了他': 'me:boy:book',
    '把扫帚接了过去': 'fat:boy:broom',
    '要他每天交一块钱': 'boy:fat:money',
    '妈妈给我买了一把伞': 'mom:me:folded',
}
_ADULTS = {'mom', 'teacher', 'cook', 'guard', 'principal', 'dad', 'gran', 'uncle', 'nan', 'aunt'}


@lru_cache(maxsize=512)
def _identify(text):
    clean = text.replace('*', '').replace('/', '')
    for token, event in _TRADES.items():
        if token in clean:
            return 'transfer', tuple(event.split(':'))
    for token, event in _CUES.items():
        if token in clean:
            return event, ()
    return '', ()


def _cue(shot):
    opts = shot['opts']
    if 'pass' in opts:
        pair = tuple(opts['pass'].split(':'))
        if len(pair) != 3 or len(shot['actors']) != 2:
            raise ValueError("pass expects two actors plus sender:receiver:item")
        return 'transfer', pair
    if 'beat' in opts:
        return opts['beat'], ()
    return _identify(shot['text'])


def travel_pose(shot,who,j,pose,u):
    """How far the head has turned away, and how much weight is on the gait."""
    key,trade=_cue(shot)
    turn=None
    weight=1.
    if key=='transfer' and trade[2]=='broom' and pose=='walk':
        weight=_ease(u,.73,.81)
    elif key=='turn_back':
        turn=1-_ease(u,.27,.61)
        weight=_ease(u,.66,.79)
    elif key=='notice' and j!=1:
        turn=1-_ease(u,.46,.74)
    elif key=='hide' and who=='girl':
        turn=_ease(u,.29,.60)
    elif key=='leave':
        turn=1-_ease(u,.08,.36)
        weight=_ease(u,.24,.34)
    elif key=='turn' and j:
        turn=_ease(u,.74,.99)
        weight=1-_ease(u,.77,.91)
    elif key in ('office','approach'):
        end=.68 if key=='office' else .8
        turn=_ease(u,end-.14,end+.12)
        weight=1-_ease(u,end-.14,end)
    elif key in ('mother','door','guard','stop','surround'):
        end={'mother':.43,'door':.45,'guard':.46,'stop':.22,'surround':.35}[key]
        weight=1-_ease(u,end-.13,end)
    elif key=='crowd':
        weight=_ease(u,.06,.18)*(1-_ease(u,.62,.74))
    elif key=='exit':
        weight=_ease(u,.32,.45)
    elif key=='move_left' and who=='girl':
        weight=_ease(u,.21,.34)*(1-_ease(u,.69,.83))
    return turn,weight


def blocking(shot, j, who, x, y, s, pose, mood, flip, badge, prop, phase, t, u):
    """Move the entire figure first; the camera follows this returned anchor."""
    key, trade = _cue(shot)
    place = shot['place']
    if key == 'transfer' and len(shot['actors']) == 2 and who in trade[:2]:
        giver, taker, item = trade
        # The hand grips meet at (360, y-144*s), even for an adult and a child.
        if who in _ADULTS:
            s /= 1.22
        natural = s*1.22 if who in _ADULTS else s
        flip = bool(j)
        x = 360+(1 if j else -1)*93*natural
        pose = 'give' if who == giver else 'reach'
        prop = item if (who == giver) == (u < .54) else None
        if u < .26 and who == taker:
            mood = 'right' if not j else 'left'
        if item == 'broom' and who == giver and u > .73:
            x -= 154*_ease(u, .73, 1)
            pose = 'walk'
        if item == 'eraser' and who == taker and u > .58:
            mood = 'happy'
    elif key in ('understood', 'late_hand', 'hesitate', 'trained') and who == 'fat':
        if key == 'understood' and u < .4:
            pose, mood = 'write', 'shy'
        if key == 'late_hand' and u < .42:
            mood = 'left'
        if key == 'hesitate':
            mood = 'left' if u < .33 else 'right' if u < .57 else 'shy'
        if key == 'trained':
            mood = 'surprise' if u < .35 else 'shy'
    elif key == 'kick':
        for start in (.36,.56):
            f = _ramp(u, start, start+.18)
            x += 17*sin(2*tau*f)*(1-f)**2
        mood = 'shy' if u < .37 else 'surprise' if u < .68 else 'sad'
    elif key == 'peek' and who == 'me':
        pose = 'write'
    elif key == 'slam':
        if u > .44:
            pose, prop = 'point', None
        y -= 12*_arc(u,.21,.47)
    elif key == 'silent':
        if who not in ('me','fat'):
            mood = 'left' if j%3==2 else 'right'
        if u > .22+.041*(j%7):
            mood = 'shy' if j%3 else 'shut'
    elif key in ('waiting','frozen'):
        if key == 'frozen':
            phase = .05
        elif pose != 'sleep':
            mood = ('left','right','shut','shy')[int(j+3*u)%4]
    elif key == 'guard':
        x = 37+270*_ease(u,.01,.53)
        if u < .46:
            pose, phase = 'walk', t*1.45
    elif key == 'exit':
        # A compressed queue holds its breath and files through the same doorway.
        x = 105+j*125-305*_ease(u,.32+.025*j,1)
        y = 712+j*30-58*_ease(u,.37,1)
        flip = True
        phase = (u-.32)*2.2
        if u < .32:
            pose, mood = 'stand', 'left'
    elif key == 'consider':
        pose, mood = ('stand','left') if u < .43 else ('nod','shy')
    elif key == 'notice':
        pose = 'back' if u < .59 or j==1 else 'stand'
    elif key in ('change_seats', 'turn'):
        if key == 'change_seats':
            x = (117,242,473,602)[j]+(1 if j<2 else -1)*_ease(u,.07,.94)*(0,370,0,362)[j]
            y = (680,833,685,760)[j]
        else:
            x = (132,454,650)[j]-_ease(u,.1,.93)*(0,153,166)[j]
            if j:
                flip = True
            if j and u > .91:
                pose = 'back'
    elif key == 'concern' and who == 'teacher':
        x -= 66*_ease(u,.34,.69)
        if u > .52:
            pose = 'nod'
    elif key == 'left_out':
        if who == 'boy':
            mood = 'right' if u < .4 else 'sad'
        else:
            x = 280 + 182*(j-1) + 367*_ease(u,.01,1)
    elif key == 'obstruct' and who == 'fat':
        x = 405-49*_ease(u,.13,.53)
        pose = 'sleep' if u < .37 else 'sit'
        s = 1.20
        y = 685
    elif key == 'example' and who == 'teacher':
        x += 37*_ease(u,.06,.55)
    elif key == 'too_quiet' and who == 'cook':
        x += 70*_ease(u,.14,.67)
        if u < .54:
            pose, mood = 'nod','right'
    elif key == 'echo' and j:
        mood = 'left' if u > .27+j*.09 else 'neutral'
    elif key == 'mimic' and who != 'boy':
        if who == 'red':
            flip = True
        if u < .28+.11*j:
            pose,mood = 'stand','left'
    elif key == 'sleep' and who == 'girl':
        if u < .18:
            pose, mood = 'sit','shy'
    elif key == 'hungry' and who == 'girl' and u > .57:
        mood = 'shy'
    elif key == 'remember' and who == 'me':
        mood = 'right' if u < .43 else 'surprise'
    elif key in ('door','leave'):
        if key == 'door':
            x = 449-215*_ease(u,0,.56)
            flip = True
            if u > .45:
                pose, mood = 'stand','surprise'
        else:
            flip = False
            x = 216+370*_ease(u,.22,1)
            if u < .24:
                pose = 'back'
    elif key == 'hide' and who == 'girl':
        x -= 37
        if u < .44:
            pose, prop, mood = 'hold','bread','surprise'
    elif key == 'crumbs':
        phase = _ramp(u,.08,.95)
    elif key == 'applause':
        phase = 1.45*t + .26*t*t
        if u > .66:
            mood = 'shut'
    elif key in ('breeze','comfort') and who in ('girl','me') and j==0:
        x = 149 if key == 'breeze' else 224
        if key == 'comfort' and u > .61:
            pose, mood = 'sit','shy'
    elif key == 'crack' and who == 'girl':
        x = 530
    elif key == 'shelter' and who == 'girl':
        mood = 'surprise' if u < .28 else 'sad'
    elif key == 'swap' and who in ('me','girl'):
        mood = 'surprise' if who=='me' else 'happy'
    elif key == 'pause' and u > .53:
        mood = 'left'
    elif key == 'move_left' and who == 'girl':
        x = 295-140*_ease(u,.21,.83)
        if u < .21 or u > .83:
            pose = 'stand'
    elif key == 'sweep':
        x = 240+170*_ease(u,.08,.9)
    elif key == 'crowd':
        x = 360+(j-2)*(145-34*_ease(u,.06,.78))
        if who == 'boy':
            mood = 'happy' if u < .42 else 'surprise' if u < .72 else 'worry'
        else:
            flip = j > 2
            if u > .74:
                pose = 'talk'
    elif key == 'buried':
        if .34<u<.63:
            pose,mood = 'sit','left'
    elif key == 'point' and who == 'fat':
        x = 241+87*_ease(u,.08,.5)
    elif key == 'whisper':
        x += 17 if who == 'me' else -17
        if who == 'boy' and u > .26:
            pose = 'talk'
    elif key == 'pencil' and u > .43:
        pose, mood = 'sit','surprise'
    elif key == 'promise' and who == 'me':
        pose = 'nod'
    elif key == 'ignore' and who == 'boy':
        x = 380+245*_ease(u,.08,.96)
        mood = 'left' if u < .3 else 'right'
    elif key == 'unpin':
        if who == 'boy':
            x = 460
            flip, badge = True, u < .48
        elif who == 'teacher':
            x, y = 278, 882
            pose, prop = 'reach', 'badge' if u >= .48 else None
    elif key == 'relief' and who == 'boy' and u > .65:
        mood = 'happy'
    elif key == 'dash':
        if who == 'boy':
            prop = 'satchel'
            x = 115+312*_ease(u,.11,.86)
            y = 799
        else:
            x = 615
    elif key == 'free':
        prop = 'satchel'
        x = 124+534*_ease(u,.01,1)
        y = 818-53*_arc(u,.38,.69)
        phase = 1.65*t
    elif key == 'surround':
        if j == 1:
            y = 835
            mood = 'left' if u < .3 else 'right' if u < .55 else 'sad'
        else:
            s = 1.25
            x = 360+(j-1)*(261-75*_ease(u,.02,.35))
            y = 787
            if u < .35:
                pose, phase = 'walk', t*1.5
    elif key == 'office':
        x, y = 132+216*_ease(u,.01,.7), 847-123*_ease(u,.05,.8)
        if u > .68:
            pose = 'back'
    elif key == 'offer' and who == 'red':
        pose = 'give'
    elif key == 'drinks':
        if u < .1+.2*j:
            pose, prop, mood = 'stand', None, 'left'
    elif key == 'approach':
        x = 98+253*_ease(u,.05,.82)
        if u > .8:
            pose = 'back'
    elif key == 'stop':
        x=351+30*_ease(u,.02,.28)
        if u<.22:
            pose,mood='walk','sad'
    elif key == 'turn_back':
        flip = True
        # Keep one skeleton during the look back and the first step.
        pose = 'walk'
        x -= 134*_ease(u,.69,1)
    elif key == 'mother' and who == 'mom':
        x = 70+192*_ease(u,.02,.45)
        if u > .43:
            pose = 'talk'
    elif key == 'calendar':
        mood='right' if u<.72 else 'sad'
    elif key == 'slow':
        x, y, phase = 221+180*_ease(u), 802+44*u, t*.57
    elif key in ('pass_by','final_rain'):
        if who == 'me':
            x = 301+76*u
            y, phase = 688, t*.55
            if key == 'final_rain':
                mood = 'right' if u < .55 else 'shy'
        else:
            prop = 'shelter'
            first = who in ('girl','pink') if key=='final_rain' else who=='girl'
            f = _ramp(u,.00 if first else .27,.68 if first else .96)
            x = -55+874*f
            y = 822 if first else 870
            s = .97
            phase = t*2.21
    elif key == 'jump':
        y -= 42*max(_arc(u,.11+.07*j,.4+.07*j),_arc(u,.51+.05*j,.79+.05*j))
    elif key == 'debate' and pose == 'talk':
        if u < .11+.055*(j%5):
            pose = 'sit'
        elif j in (0,3,7):
            pose = 'raise'
    elif key == 'petition' and who == 'red':
        pose = 'give'
    elif key == 'signature' and u < .28:
        pose = 'sit'
    return x,y,s,pose,mood,flip,badge,prop,phase


def acting(shot,who,j,t,u,pose):
    """Return un-eased, one-shot arm progress and gaze in screen coordinates."""
    key, trade = _cue(shot)
    action = gaze = None
    if key == 'transfer' and trade and who in trade[:2]:
        action = (_ramp(u,.19,.48) if who == trade[0] else _ramp(u,.28,.51))
        action *= 1-_ramp(u,.56,.72) if trade[2]=='broom' and who==trade[0] else 1-_ramp(u,.59,.86)
        gaze = 1 if not j else -1
    elif key == 'unpin':
        if who == 'teacher':
            action = _ramp(u,.06,.42)*(1-_ramp(u,.55,.94))
            gaze = 1
        else:
            gaze = -.8
    elif key in ('offer','petition'):
        action, gaze = _ramp(u,.19,.69), 1 if j==0 else -1
    elif pose == 'raise':
        if key=='late_hand':
            action = _ramp(u,.47,.87)
        elif key=='understood':
            action = _ramp(u,.4,.76)
        elif key=='early_hand':
            action = _ramp(u,.035,.66)
        elif key=='trained':
            action = 1
        elif key=='chorus':
            action = _ramp(u,.055+.047*((j*5)%4),.51+.047*((j*5)%4))
        elif key=='protest':
            action = _ramp(u,.12,.42)
        elif key=='veto':
            action = _ramp(u,.29,.51)
        elif shot['place']=='room':
            action = _ramp(u,.045*(j%3)+.087*(j//3),.43+.045*(j%3)+.087*(j//3))
    elif key in ('look_left','look_right','peek'):
        gaze = (-1 if key=='look_left' or j else 1)*_ease(u,.22,.48)
        if u > .77:
            gaze *= 1-_ease(u,.77,.96)
    elif key == 'silent' and who in ('me','fat'):
        gaze = (1 if who=='me' else -1)*(1-_ease(u,.12,.4))
    elif key in ('watch','calendar'):
        gaze = .95*(1-_ease(u,.72,.91))
    elif key == 'guard':
        action = _ramp(u,.46,.67)
    elif key == 'mother' and who=='mom':
        action = _ramp(u,.43,.68)
        gaze = .63+.27*_ease(u,.30,.52)
    elif key == 'turn_back':
        gaze = -.74*_ease(u,.34,.52)
    elif key == 'door':
        gaze = -.63+.91*_ease(u,.35,.58)
    elif key in ('point','example','promise'):
        action = _ramp(u,.1,.6)
    elif key == 'slam':
        action = _ramp(u,.54,.72)
    elif key in ('crumbs','hide','ink','echo'):
        action = 1
    elif key == 'consider':
        action = _ramp(u,.43,.82)
    elif key == 'crowd':
        gaze = (1 if j<2 else -1) if who!='boy' else cos(2.75*pi*u)
    elif key == 'whisper':
        gaze = -1 if j else 1
    elif key == 'frozen':
        gaze = cos(pi*(j+_ease(u,.23,.41)))
    return action, gaze



# Each channel is evaluated in seconds. A listener can finish reacting during
# a silent tail, independently of the mouth and of the shot's total length.


class Performance(NamedTuple):
    side: int
    pelvis: float
    compress: float
    lean: float
    chin: float
    cant: float
    yaw: float
    lift: float
    blink: float
    palm: float
    second: float
    variant: str
    smile: float
    pen: float


@lru_cache(maxsize=96)
def accents_at(energy, start, end, fps):
    """One stressed syllable per phrase. Do not bounce on every vowel."""
    left,right=max(0,start),min(len(energy),end)
    window=max(1,round(.095*fps))
    sums=[0.]
    for v in energy:
        sums.append(sums[-1]+v)
    def strength(k):
        a,b=max(left,k-window),min(right,k+window)
        return (sums[b]-sums[a])/max(1,b-a)
    if right-left<3:
        return ()
    candidates=sorted(range(left,right), key=strength, reverse=True)
    peaks=[]
    for k in candidates:
        if len(peaks)==3 or strength(k)<.135:break
        if all(abs(k-n)>.86*fps for n in peaks):
            peaks.append(k)
    return tuple(k/fps for k in sorted(peaks))


def performance(shot, pose, mood, who, j, i, t, u, duration, flip, gaze,
                speakers, rows, seed, accents, cue):
    seated=shot['place'] in ('seat','room')
    room=shot['place']=='room'
    quiet=mood in ('sad','shy','worry')
    happy=mood=='happy'
    local=-1 if flip else 1
    # A cut to the next voice must not reverse the speaker's working arm.
    partner=None if pose=='talk' else next((k for k in speakers if k!=j),None)
    if partner is None and len(rows)>1:
        partner=j+1 if j<len(rows)-1 else j-1
    side=(1 if partner is None or partner>j else -1)*local
    if mood in ('left','right'):
        side=1 if mood=='right' else -1
    if gaze is not None and abs(gaze)>.04 and partner is None and cue in ('look_left','look_right'):
        side=local*(1 if gaze>0 else -1)
    speaktime=accents[0] if accents else .34*duration
    at=min(.51*duration,max(.18,speaktime))
    # Avoid making all the pupils react in reading order.
    lag=.035*((seed*7+j*5)%6)
    start=min(.33*duration,.06+lag)
    if pose!='talk' and speakers and j not in speakers:
        start=min(.39*duration,at+.07+lag*.65)
    if cue in ('peek','look_left','look_right'):start=.19*duration
    if cue=='silent':start=(.11+.024*((seed+3*j)%8))*duration
    if cue=='frozen':start=.53*duration+lag
    if len(rows)==2 and happy and pose=='sit' and any('.wave' in r[0] for r in rows):
        start=.23*duration
    elif cue=='recording':
        start={'dad':.055,'me':.24,'mom':.49}[who]*duration
    elif cue=='uneasy':start=(.055 if who=='boy' else .39)*duration
    elif cue in ('confession','news') and who=='me':
        start=.37*duration
    elif pose in ('sit','stand') and len(rows)>1 and not speakers:
        start+=min(.52,duration*.24)*(((j+i)%len(rows))/max(1,len(rows)-1))
    pace=min(.63,max(.28,.34*duration))*(1.18 if quiet else .83 if happy else 1)
    def go(delay=0, span=1):
        return _ease(t,start+delay*pace,start+(delay+span)*pace)
    def beat(x,width=.33):
        return _ease(t,x-width*.63,x)*(1-_ease(t,x,x+width))
    def relax(delay=0):
        return _ease(u,.59+delay,.93+delay)
    # A small counterweight precedes the move. The head leads the ribcage,
    # then the wrist catches up. Offset the release as well as the onset.
    head=go(-.05,.66)-.16*go(.61,.44)
    body=go(.17,.85)-.15*go(1,.56)
    hand=go(.39,.86)-.1*go(1.26,.5)
    settle=.27 if quiet else .60
    if cue in ('look_left','look_right','peek'):settle=.94
    if cue=='silent':settle=.08
    head*=1-settle*relax()
    body*=1-settle*relax(.045)
    hand*=1-settle*relax(.065)
    catch=beat(start+pace*.66,pace*.63)
    recoil=beat(start+.08*pace,.53*pace)
    press=go(.28,.79)*(1-.47*relax())
    turn=side*head
    shift=side*(body-.28*recoil)
    lean=side*(body*6.5-1.4*recoil)
    pelvis=shift*(3.3 if seated else 6.1)
    compress=2.4*body+1.6*recoil
    chin=4.3*catch-2.3*head
    cant=side*(4.5*head-2.6*catch)
    eyebrow=.85*catch
    blink=0.
    variant='rest'
    palm=hand
    second=0.
    smile=0.
    pen=0.
    if pose in ('talk','stand','sit','nod'):
        if pose=='talk':
            variant='explain'
            if quiet:variant='confide'
            elif mood=='angry':variant='insist'
            elif (i+j)%3==0:variant='offer'
            # Lift just before the word. Return to a different rest position.
            marks=accents or (at,)
            stress=max(beat(k,.35) for k in marks)
            after=max(beat(k+.115,.32) for k in marks)
            reach=max(beat(k+.035,.52) for k in marks)
            end=1-_ease(t,marks[-1]+.12,marks[-1]+.64)
            palm=(.52*go(-.34,.74)+.52*reach)*(.32+.68*end)
            second=.65*hand if quiet or len(marks)>1 else .16*hand
            lean=side*((4.8 if quiet else 3.6)*body+(3.6 if mood=='angry' else 2.8)*stress)
            chin=5.8*after-4.6*stress+(3.7*body if quiet else -2.1*head)
            cant=side*(4.1*head-3.7*stress)
            eyebrow=stress
            compress=2.6*after-2.3*stress
            turn=side*(.39+.54*head-.29*relax())
            if quiet:
                # Look down at the hands, then risk a glance at the listener.
                chin+=4.3*beat(.27*duration,.42)
                turn*=.38+.62*go(.61,.86)
                blink=beat(start+.6*pace,.102)
        else:
            if cue=='silent':
                variant='withdraw'
                lean=side*2.3*body
                turn=side*(.76-.71*head)
                chin=9.5*body+2.5*catch
                compress=5.3*body
                blink=beat(start+.55*pace,.145)
                second=.76*hand
            elif cue in ('look_left','look_right','peek') or mood in ('left','right'):
                variant='listen'
                if cue in ('look_left','look_right','peek'):
                    lean*=1.24
                    turn*=1.13
                    chin=4.1-7.2*head+2.1*catch
                    blink=beat(.79*duration,.097)
            elif quiet:
                variant='withdraw' if seated else 'clasp'
                second=go(.88,.77)*(1-.38*relax(.06))
                chin=8.4*press+2.4*catch-4.6*relax()
                compress=4.6*body+1.7*catch
                lean=side*(2.9*body-3.6*relax())
                turn=side*(.78*head-.43*press)
                blink=beat(start+.94*pace,.145)
                cant=-side*5.2*head
            elif happy:
                variant='greet' if len(rows)==2 and any('.wave' in r[0] for r in rows) else 'listen'
                smile=go(.22,.62)*(1-.63*relax())
                chin=5.4*catch-4.7*body
                compress=-4.5*body+3*catch
            elif mood=='surprise':
                variant='startle'
                lean=-side*5.8*head
                chin=-6*head
                eyebrow=1.3*head
                second=.78*hand
            else:
                variant='listen'
            if pose=='nod':chin*=.35
            if len(rows)==1 and mood not in ('left','right') and not quiet:
                turn*=.52
    elif pose in ('read','write','hold'):
        variant='study'
        turn=.46*sin(2.9*t-.9)
        lean=side*(3.4*body-2*relax())
        chin=6.8*body-5*relax()
        cant=side*(5.4*body-4.7*relax())
        if pose=='write':
            if cue=='peek':
                pen=_ease(u,.08,.29)*(1-_ease(u,.76,.96))
                turn=side*head
                lean=side*7.8*body
                chin=3.3-9*head
                cant=side*5*head
            else:pen=.53*beat(at+.42,.25)
        if pose=='read':
            smile=.64*go(.55,.68) if happy else 0.
            palm=go(.16,.9)*(1-.83*relax())
    elif pose in ('give','reach'):
        variant='pass'
        # Both actors watch the object first. The receiver takes its weight
        # before drawing it in. Off-hand comes under the item after contact.
        active=_ease(u,.12,.52)*(1-_ease(u,.57,.93))
        lean=4.8*active
        pelvis=3.6*active
        compress=3.2*active
        chin=7.2*active-3.6*beat(.8*duration,.38)
        cant=3.6*active-3.8*relax()
        turn=.54+.42*active
        smile=_ease(u,.57,.78) if happy else 0.
        palm=_ease(u,.56,.84) if pose=='reach' else 1-_ease(u,.12,.39)
    elif pose in ('raise','wave','point','clap','shrug'):
        variant='signal'
        prep=beat(start+.13,.28)
        lean=-2.4*body+2*prep
        chin=4.2*prep-4.7*body
        compress=3.8*prep-1.8*body
        turn=side*.64*head
        smile=.82*head if happy else 0.
    elif pose not in ('walk','run','raincoat','umbrella','bag'):
        return None
    else:
        return None
    if variant=='clasp' and len(rows)>1:
        if mood=='worry' or who in _ADULTS:
            # One hand reaches for the collar. The other stays by the hip.
            variant='collar'
            cant=side*3.8*head
            chin*=.58
            second=0.
        elif (j+i)%3==1:
            variant='listen'
            palm*=.45
            second=0.
    if cue=='recording':
        # The father reaches to stop the playback in the following cut.
        if who=='dad':
            variant='phone'
            turn=.32*head
            lean=8.3*body
            chin=9.1*body
            palm=go(.25,1.7)
            compress=4.2*body
        elif who=='me':
            variant='clasp'
            chin=10*body
            compress=6*body
            cant=-4.2*head
            turn=-.5*head
        elif who=='mom':
            variant='listen'
            chin=-2.4*head
            turn=-1.16*head
            lean=-6.7*body
            palm*=.24
    if cue=='uneasy':
        if who=='boy':
            variant='collar'
            turn=.63*head+.37*relax()
            chin=5.4*catch-3.8*relax()
        else:
            variant='clasp'
            second=go(.81,.79)
            chin=7.1*body
            turn=-.96*head
    if cue in ('news','confession') and who=='me':
        variant='listen'
        first=go(-.35,.8)
        lean=-6.7*body
        turn=-.94*first
        chin=6.1*beat(start+pace,.45)-3.1*relax()
        eyebrow=first-.71*relax()
        second=0.
        palm=hand*(1-.46*relax())
    if cue=='frozen':
        lean*=.25
        palm*=.25
        pelvis*=.22
        chin*=.42
    if room:
        lean*=.72
        pelvis*=.67
    return Performance(side,pelvis,compress,lean,chin,cant,turn,eyebrow,
                       blink,palm,second,variant,smile,pen)


def _glint(d, x,y,r):
    if r<1:
        return
    d.polygon([(x+cos(i*pi/4)*r*(.23 if i%2 else 1),
                y+sin(i*pi/4)*r*(.23 if i%2 else 1)) for i in range(8)],'#fff6c0')


def _ring(d,x,y,w,h,u,color='#ac493b'):
    f=_ease(u,.18,.68)
    if f<=0:
        return
    a=[-.62*pi+2.07*pi*f*i/42 for i in range(43)]
    d.line([(x+w*cos(k),y+h*sin(k)+2*cos(3*k)) for k in a],color,4,joint='curve')


def _cross(d,x,y,r,f):
    d.rectangle((x-r-5,y-r-6,x+r+5,y+r+6),'#2c4840')
    if f<=0:
        return
    q=_ramp(f,0,.47)
    px,py=x-r+2*r*q,y-r+2*r*q
    d.line((x-r,y-r,px,py),'#f18e72',6)
    if f>.51:
        q=_ramp(f,.51,1)
        px,py=x+r-2*r*q,y-r+2*r*q
        d.line((x+r,y-r,px,py),'#f3a288',6)
    if 0<f<1:
        d.line((px,py,px+48,py+27),'#cd6559',11)
        d.line((px,py-3,px+48,py+24),'#ffb197',6)
        d.ellipse((px+25,py+10,px+66,py+42),'#d49568')
        d.polygon([(px+51,py+12),(px+114,py+53),(px+79,py+87),
                   (px+31,py+39)],'#efb58a')


def _eraser(d,u):
    # Remove just the graphite on the final line and leave the blue ruling.
    travel=_ease(u,.07,.77)
    x=495-261*travel+23*sin(11*pi*travel)
    y=620+13*sin(7*pi*travel)
    if travel>0:
        left=min(502,518-291*travel)
        d.rectangle((left,591,512,653),'#f5e8ce')
        d.line((left,606,512,606),'#b6c6bd',1)
    for i in range(round(22*travel)):
        xx,yy=470-10*i,653+4*sin(1.8*i)+6*cos(i)
        d.line((xx,yy,xx+4,yy+3),'#ba9d77',3)
    # Match the eraser painted into the still before it lifts off the page.
    x+=(_ease(u,.76,1))*257
    y+=71*(1-_arc(u,0,1))
    d.rectangle((441,650,565,730),'#f5e8ce')
    d.line((441,657,565,657),'#b6c6bd',1)
    d.line((441,708,565,708),'#b6c6bd',1)
    d.polygon([(x-48,y-16),(x+47,y-29),(x+57,y+23),(x-39,y+34)],'#b99c80')
    d.polygon([(x-50,y-23),(x+45,y-36),(x+54,y+16),(x-41,y+27)],'#dd998b')
    d.polygon([(x-50,y-23),(x-14,y-28),(x-5,y+22),(x-41,y+27)],'#fff1dc')


def _finger(d,x,y,left,skin='#eeaf7f'):
    sign=1 if left else -1
    d.polygon([(x-35*sign,y),(x+27*sign,y+4),(x+40*sign,y+100),
               (x-20*sign,y+170),(x-110*sign,y+126)],'#bf8057')
    d.polygon([(x-34*sign,y),(x+26*sign,y),(x+36*sign,y+95),
               (x-22*sign,y+161),(x-112*sign,y+121)],skin)
    d.ellipse((x-31,y-38,x+31,y+38),skin)
    d.ellipse((x-20,y-26,x+20,y+5),'#f9c9a5')
    d.line((x-18,y+31,x+17,y+30),'#cc855e',2)
    d.polygon([(x-87*sign,y+76),(x+42*sign,y+94),(x+21*sign,y+270),
               (x-170*sign,y+268)],'#cd8d2a' if not left else '#b45040')


def _closeup(d,shot,key,u,t):
    kind=shot['opts'].get('kind','')
    words=' '.join(shot['actors'])
    if key=='cross':
        if words.count('×')==1:
            _cross(d,360,599,28,_ramp(u,.18,.74))
        else:
            for j in range(2):
                _cross(d,480+60*j,644,20,_ramp(u,.08+.4*j,.44+.4*j))
    elif key=='erase':
        _eraser(d,u)
    elif key=='insult':
        _finger(d,542+18*_ease(u,.64,1),677-49*_ease(u,.1,.37)+257*_ease(u,.58,.95),False)
    elif key=='decimal':
        _ring(d,285,528,68,44,u)
    elif key=='five':
        for j in range(5):
            _glint(d,220+j*78,680,23*_arc(u,.05+.13*j,.31+.13*j))
    elif kind=='cash':
        if key=='cash':
            # His hand goes halfway, stops, then takes the money.
            _finger(d,566,887-170*_ease(u,.02,.32)-64*_ease(u,.49,.67),False)
        else:
            _finger(d,141,641+214*_ease(u,.22,.52),True)
    elif kind=='meal' and '午餐' in words:
        for i,x in enumerate([184,233,294,482]):
            f=(.62*t+.3*i)%1
            if .05<f<.92:
                y=477-81*f
                d.line([(x+6*sin(j*.65+5*f),y-j*4) for j in range(10)],
                       '#fff4d8',max(1,round(4*sin(pi*f))),joint='curve')
    elif kind=='vote' and '票' in words and '游乐园' not in words:
        if '零票' in words:
            _ring(d,447,593,61,36,u)
        else:
            _ring(d,471,557,88,35,u)
    elif kind=='exam' and '名' not in words and '解' in words:
        # Pencil hovers above a blank answer without laying down graphite.
        x=290+24*sin(9*u)+34*_ease(u,.19,.58)
        y=594+12*cos(16*u)+124*(1-_arc(u,0,1))
        d.polygon([(x,y),(x+41,y+20),(x+145,y+173),(x+121,y+187),(x+7,y+42)],'#bb8135')
        d.polygon([(x,y),(x+41,y+20),(x+37,y+37),(x+7,y+42)],'#f8d09c')
        d.polygon([(x,y),(x+12,y+6),(x+3,y+15)],'#363331')
        d.line((x+39,y+30,x+138,y+169),'#edbb44',11)
    elif kind=='list' and '免费午餐登记' in words:
        _ring(d,429,618,68,43,u)
    elif kind=='flower':
        for i in range(3):
            _glint(d,280+i*81,523-i%2*31,24*_arc(u,.11+.15*i,.43+.15*i))


def _breeze(d,x,y,t):
    for j in range(3):
        f=(t*.74+j*.21)%1
        yy=y+60+j*19+120*f
        xx=x-12+80*f
        d.line([(xx+.7*k,yy+k+6*sin(f*tau+k*.04)) for k in range(0,45,3)],
               '#e8e6c9',2)


def _impact(d,x,y,u):
    for j in range(5):
        a=pi*(1.08+.21*j)
        r=30*_ease(u)
        q=2*(1-u)
        if q>.25:
            xx,yy=x+r*cos(a), y+r*sin(a)
            d.ellipse((xx-q,yy-q,xx+q,yy+q),'#d3e7df')
    if u<.93:
        d.arc((x-29*u,y-5*u,x+29*u,y+5*u),0,168,'#d2e4db',2)


def accents(im,shot,t,u):
    """Foreground effects, including animated tabletop props and afterbeats."""
    key, trade = _cue(shot)
    opts=shot['opts']
    place=shot['place']
    d=ImageDraw.Draw(im)
    if place=='note':
        _closeup(d,shot,key,u,t)
        return
    if place in ('room','seat','class') and opts.get('clock'):
        cx,cy=(196 if opts.get('side')=='reverse' else 524),177
        a=-pi/2+tau*(int(49+10*u) if key in ('watch','waiting') else int(7+t))/60
        d.line((cx,cy,cx+18*cos(a),cy+18*sin(a)),'#ae4736',2)
        d.ellipse((cx-2,cy-2,cx+2,cy+2),'#974433')
    if opts.get('side') in ('fan','twofans'):
        _breeze(d,90,285,t)
        if opts['side']=='twofans':
            _breeze(d,210,285,t+.35)
    if key=='kick':
        for start in (.36,.56):
            f=_ramp(u,start,start+.15)
            if 0<f<1:
                for j in range(3):
                    a=-.59+.47*j
                    x,y=528+35*f*cos(a),703+45*sin(a)
                    d.line((x,y,x+25*(1-f)*cos(a),y+23*(1-f)*sin(a)),'#ffe1a2',4)
    elif key=='slam' and u>.44:
        for i in range(4):
            f=_ramp(u,.44,.69+i*.05)
            x=360+(i-1.5)*120*f
            y=545+307*f*f-45*sin(f*pi)
            h=35-26*f
            lean=(i-1.5)*18*sin(f*pi)
            d.polygon([(x-57,y-h+lean),(x+57,y-h-lean),(x+61,y+h-lean),
                       (x-62,y+h+lean)],'#ffedcc',outline='#bc9372')
            for w in (-.45,.09,.55):
                d.line((x-40,y+h*w+lean*.72,x+32,y+h*w-lean*.57),'#ad9b7d',2)
    elif key=='reward':
        for i in range(9):
            row,col=divmod(i,3)
            f=_arc(u,.04+.075*i,.22+.075*i)
            x=360+(col-1)*(195+18*row)+[0,38,-19][row]
            _glint(d,x-41,[447,609,795][row],17*f)
    elif key in ('glare','light'):
        if key=='light':
            if .24<u<.29 or .35<u<.42:
                d.line((13,79,148,79),'#fff5c7',6)
        else:
            x=95+239*_ease(u)
            d.polygon([(x+68,112),(x+85,112),(x+7,307),(x-10,307)],'#d8d4ac')
    elif key=='echo':
        for i in range(3):
            f=_ramp(u,.17+.11*i,.51+.11*i)
            if 0<f<1:
                r=10+55*f
                d.arc((151-r,635-r,151+r,635+r),325,397,'#fff2cd',3)
    elif key=='crumbs':
        for j in range(5):
            f=_ramp(u,.23+.06*j,.62+.06*j)
            if f>0:
                x=310+(19+27*j)*f
                y=591+216*f*f-29*f
                d.polygon([(x,y),(x+6,y-1),(x+2,y+6)],'#f4d998')
    elif key=='heat':
        for i in range(3):
            f=(t*.72+.2*i)%1
            x=200+i*216
            y=633+42*f
            d.ellipse((x-3,y-6,x+3,y+3),'#9acecf')
    elif key=='ink':
        for i in range(8):
            f=_ease(u,.12+.05*i,.61+.04*i)
            x=484+(i%4)*12
            y=629+13*(i//4)
            d.ellipse((x-7*f,y-2*f,x+6*f,y+4*f),'#728a92')
            if f>.47:
                d.line((x,y+2,x+1,y+11*f),'#72909b',2)
        if u>.46:
            f=_ramp(u,.46,.88)
            x,y=514,652+74*f*f
            d.ellipse((x-3,y-5,x+3,y+4),'#7596a4')
    elif key=='sweep':
        for j in range(12):
            x=362+11*j+122*_ease(u,.08+.04*j,.37+.04*j)
            y=838+7*sin(4*j)-11*_arc(u,.13+.04*j,.43+.04*j)
            d.polygon([(x,y),(x+8,y-5),(x+10,y+1),(x+2,y+2)],'#947448')
    elif key=='socks':
        for i in range(2):
            f=(t*1.7+i*.5)%1
            x=360+(1 if i else -1)*31
            y=803+37*f*f
            d.ellipse((x-3,y-4,x+3,y+3),'#81a7ae')
            _impact(d,x,844,f)
    elif key=='calendar':
        # A two-week row of hand-drawn marks, tucked into the wall by the window.
        d.rectangle((507,251,639,332),'#96734c')
        d.rectangle((510,248,641,328),'#f5e9cf')
        d.rectangle((510,248,641,264),'#ad503d')
        for i in range(14):
            x=522+i%7*18
            y=281+i//7*25
            d.rectangle((x-7,y-8,x+7,y+8),outline='#c7b59c',width=1)
            if i<14*_ease(u,.06,.87):
                d.line((x-4,y-5,x+4,y+5),'#ab513e',2)
                d.line((x-4,y+5,x+4,y-5),'#ab513e',2)
    elif key in ('pass_by','final_rain'):
        for i in range(2):
            f=_ramp(u,.27 if i else 0,.96 if i else .68)
            for step in range(1,8):
                v=(f-step/8)*6
                if 0<v<1:
                    _impact(d,-55+874*step/8,870 if i else 822,v)
