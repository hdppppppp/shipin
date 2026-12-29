"""One broken dispenser, two drafts, and a faithfully photographed meeting."""
from functools import lru_cache
from math import sin,pi
from PIL import Image,ImageDraw
from stage44 import (actor,hold,room,offsets,cup,paper,INK,PAPER,TEAL,RED,GOLD,BLUE,
                     text,line,dot,ease,grip,person,chair,desk,bare_table,writing_hand,pointing_hand)
from acts43 import table_surface

CUTS = {
 'w_opening','w_rule_speak','w_rule_paper','w_teacher_reason','w_county_visit',
 'w_public_funds','w_selected','w_write_page','w_broken','w_queue','w_queue_bell',
 'w_wet_sleeve','w_last_line','w_repair_request','w_bring_draft','w_strike',
 'w_reported','w_still_broken','w_wait_time','w_dont_repeat','w_what_say',
 'w_teacher_thinks','w_wish','w_books_suggest','w_books_wish','w_new_page',
 'w_thanks','w_convenient','w_books_end','w_point_sentence','w_downstairs',
 'w_add_words','w_first_floor_words','w_all_true','w_check_day','w_half_cup',
 'w_right_temperature','w_meeting_start','w_ask_truth','w_unfold','w_teacher_nod',
 'w_read_thanks','w_read_books','w_take_notes','w_good_suggestion','w_anything_else',
 'w_look_paper','w_paper_bottom','w_shake_head','w_teacher_praise','w_no_mistake',
 'w_posted_photo','w_photo_detail','w_photo_caption','w_friend_looks','w_did_you',
 'w_point_notebook','w_he_wrote','w_when_repair','w_no_answer','w_empty_cups','w_stairs_bell'
}

def dispenser(d,x,y,s=1,broken=False):
    d.rectangle((x-60*s+5,y-197*s+5,x+60*s+5,y+5),fill='#8c8c76')
    d.rectangle((x-60*s,y-197*s,x+60*s,y),fill='#d8ddd1')
    d.rectangle((x-54*s,y-190*s,x+54*s,y-155*s),fill=TEAL)
    text(d,x,y-174*s,'饮用水',round(18*s),PAPER)
    d.rectangle((x-45*s,y-147*s,x+45*s,y-64*s),fill='#879c92')
    d.rectangle((x-36*s,y-140*s,x+36*s,y-74*s),fill='#4d665f')
    for side,col in ((-1,BLUE),(1,RED)):
        dot(d,x+side*21*s,y-131*s,7*s,col)
        line(d,[(x+side*21*s,y-122*s),(x+side*21*s,y-105*s)],'#ddd8c3',5*s)
    d.rectangle((x-43*s,y-69*s,x+43*s,y-59*s),fill='#7b8678')
    for j in range(9):line(d,[(x+(-36+j*9)*s,y-68*s),(x+(-36+j*9)*s,y-61*s)],'#45584e',2*s)
    if broken:
        d.rectangle((x-65*s,y-57*s,x+65*s,y-11*s),fill=PAPER)
        text(d,x,y-34*s,'暂停使用',round(23*s),RED)
    else:dot(d,x+39*s,y-172*s,3*s,'#a7c783')

@lru_cache(maxsize=3)
def corridor_plate(floor=2):
    im=Image.new('RGBA',(720,1280),'#e4d3b2');d=ImageDraw.Draw(im)
    d.rectangle((0,0,720,83),fill='#d1bb92')
    d.rectangle((0,650,720,1280),fill='#b9aa8d')
    d.rectangle((0,643,720,658),fill='#9d8b6c')
    for j in range(6):line(d,[(j*151-34,650),(j*171-68,1280)],'#a2957e',2)
    for y in (769,972,1230):line(d,[(0,y),(720,y)],'#a99d83',2)
    d.rectangle((33,177,263,516),fill='#a4b6a7')
    for x in (39,143,257):d.rectangle((x,177,x+7,516),fill='#d9ccaa')
    d.rectangle((30,516,275,529),fill='#b1916b')
    d.rounded_rectangle((465,175,640,238),7,fill=TEAL)
    text(d,551,206,'二楼' if floor==2 else '一楼',36,PAPER)
    dispenser(d,550,697,1.28,floor==2)
    if floor==2:
        d.rectangle((425,770,664,806),fill=PAPER)
        text(d,545,787,'已报修',26,'#927b5a')
    return im

def corridor(im,floor=2):im.paste(corridor_plate(floor))

def cup_actor(im,x,y,who,s,t,*,mood='neutral',eyes=0,jaw=0,level=0,**kw):
    hx,hy=x+44*s,y-120*s
    palms=actor(im,x,y,who,s,t,mood=mood,eyes=eyes,jaw=jaw,
        hands={1:(44,-119),-1:(-40,-103)},**kw)
    cup(ImageDraw.Draw(im),hx+10*s,hy-9*s,.72*s,level)
    grip(ImageDraw.Draw(im),*palms[1],s,who,1)

def water_scene(im,k,t,u,v):
    second=k in {'opening','rule_speak','broken'}
    corridor(im,2 if second else 1);d=ImageDraw.Draw(im)
    if k in {'opening','rule_speak','broken'}:
        cup_actor(im,282,865,'me',1.55,t,mood='worry',eyes=.8)
        if k=='rule_speak':actor(im,99,818,'teacher',1.21,t+.4,eyes=.8,jaw=v)
        if k=='broken':
            d.rectangle((319,315,451,387),fill=PAPER)
            text(d,385,351,'两个星期',26,RED)
        return
    if k in {'queue','queue_bell'}:
        for j,who in enumerate(('me','boy','girl')):
            cup_actor(im,102+156*j,888-j*57,who,1.28-j*.08,t+j*.4,eyes=.8,
                      mood='surprise' if k=='queue_bell' else 'neutral')
        if k=='queue_bell':
            q=sin(pi*ease(u,.03,.7))
            for side in (-1,1):line(d,[(360+side*30,127),(360+side*(30+19*q),113)],GOLD,4)
        return
    if k=='wet_sleeve':
        q=ease(u,.03,.9);x=249+177*q;y=857
        cup_actor(im,x,y,'mint',1.49,t,mood='surprise' if u>.32 else 'neutral',eyes=.7,level=1,
                  step=(x-249)/(79*1.49),weight=1-ease(u,.67,.97))
        # Water stays on the same sleeve after the spill.
        px=x+48*1.49;py=y-110*1.49
        d.polygon([(px-20,py+4),(px+1,py-4),(px+12,py+24),(px-5,py+48)],fill='#598c81')
        if .2<u<.64:
            for j in range(6):
                q=ease(u,.2,.64);dot(d,px+13+8*j,py-10+71*q+11*j,3,'#b0d5cb',6)
        return
    if k in {'county_visit','check_day'}:
        actor(im,175,869,'teacher',1.62,t,eyes=.8,hands={1:(82,-150)})
        actor(im,373,867,'uncle',1.73,t+.4,eyes=.8)
        cup_actor(im,609,879,'me',1.21,t+.8,eyes=-.8)
        return
    if k in {'half_cup','right_temperature'}:
        # The cup moves from the blue tap to the same visitor's mouth.
        drink=ease(u,.55,.88) if k=='half_cup' else 1
        cx=523-104*drink;cy=562-37*drink
        palms=actor(im,384,866,'uncle',1.72,t,eyes=.65,jaw=v if k=='right_temperature' else 0,
                    hands={1:((cx-384-13)/1.72,(cy+8-866)/1.72)})
        if k=='half_cup' and u<.47:
            line(d,[(523,541),(523,562)],'#a9d2c7',3)
        cup(d,cx,cy,1.16,1)
        grip(d,*palms[1],1.72,'uncle',1)
        return
    raise ValueError(k)

def document(im,k,t,u):
    d=table_surface(im)
    old=k in {'last_line','repair_request','strike','rule_paper','public_funds'}
    d.rectangle((96,188,633,871),fill='#8d6a48')
    d.rectangle((85,177,621,860),fill=PAPER)
    if k=='public_funds':
        text(d,352,258,'校园饮水设施',43,TEAL)
        text(d,352,342,'财政拨款',52,RED)
        for j,word in enumerate(('项目：教学楼饮水机','一楼一台  二楼一台','用途：学生饮用水')):
            text(d,352,472+j*85,word,31,INK)
        d.rectangle((147,742,560,745),fill='#bb9f76')
        text(d,352,794,'县级教育设施项目',28,TEAL)
        return
    text(d,350,245,'我的发言',45,TEAL)
    for y in range(314,814,71):line(d,[(119,y),(585,y)],'#dfc9a0',2)
    if old:
        lines=['二楼的饮水机','坏了两个星期','我们要下楼排队','小川洒了一袖子','能不能先把二楼修好']
        for j,word in enumerate(lines):
            amount=ease(u,.08,.73) if k=='last_line' and j==4 else 1
            if amount>0:text(d,352,349+j*84,word[:max(1,round(len(word)*amount))],33,INK)
        if k=='strike':
            q=ease(u,.08,.82)
            for j in range(5):
                r=ease(q*5-j,0,.65)
                if r:line(d,[(136,349+j*84),(136+433*r,349+j*84)],RED,4)
            active=min(4,int(q*5));part=q*5-active
            x=136+433*ease(part,0,.65);y=349+active*84
            if part>.65 and active<4:
                lift=ease(part,.65,1);x=569-433*lift;y+=84*lift-19*sin(pi*lift)
            writing_hand(d,x,y,s=.74,who='teacher')
        elif k=='last_line':
            writing_hand(d,174+365*ease(u,.08,.73),685,s=.74)
        elif k=='repair_request':
            q=ease(u,.15,.7);line(d,[(139,721),(139+428*q,721)],RED,3)
        return
    corrected=k in {'first_floor_words','all_true','paper_bottom'}
    reveal=ease(u,.1,.75) if k=='new_page' else 1
    words=['感谢县里关心','新机器很方便','希望图书角','多添一些课外书']
    for j,word in enumerate(words):
        if reveal<j*.23:continue
        y=(359,475,613,690)[j]
        if j==1:
            if corrected or k=='add_words':
                text(d,411,y,word,35,INK)
                q=ease(u,.12,.79) if k=='add_words' else 1
                if q>0:text(d,186,y,'一楼的'[:max(1,round(q*3))],30,INK)
                line(d,[(237,493),(250,481),(263,493)],RED,3)
                if k=='add_words':writing_hand(d,147+79*q,478,s=.73,who='teacher')
            else:text(d,411,y,word,35,INK)
        else:text(d,352,y,word,35,INK)
    if k in {'thanks','convenient','books_end','point_sentence'}:
        y={'thanks':359,'convenient':475,'books_end':690,'point_sentence':475}[k]
        if k=='point_sentence':
            # One finger reaches the sentence instead of drawing a second pen.
            q=ease(u,.05,.67)
            pointing_hand(d,438,518-27*q,.9)
        else:line(d,[(154,y+30),(552,y+30)],'#b59661',3)
    if k=='paper_bottom':
        line(d,[(151,784),(554,784)],'#c7b18b',2)
        # The unused space below is visible: the repair request is absent.

def teacher_pair(im,k,t,u,v):
    room(im);d=ImageDraw.Draw(im)
    mx,my=224,890;tx,ty=536,890
    explain=k in {'teacher_reason','reported','wait_time','dont_repeat','wish','books_suggest'}
    me_speaks=k in {'still_broken','what_say','downstairs'}
    q=sin(pi*ease(u,.08,.81))
    actor(im,mx,my,'me',1.56,t,mood='worry' if k not in {'selected','books_wish'} else 'happy',
          eyes=.8,jaw=v if me_speaks else 0,hands={1:(52+17*q,-119-14*q)})
    palms=actor(im,tx,ty,'teacher',1.76,t+.4,eyes=-.8,jaw=v if explain else 0,
          hands={-1:(-59-12*q,-134-9*q),1:(36,-122)},
          nod=.45*q if k=='teacher_thinks' else 0,lookdown=.4)
    bare_table(d,788)
    crossed=k not in {'rule_paper','bring_draft','selected','teacher_reason','downstairs'}
    mode='blank' if k in {'rule_paper','selected','teacher_reason'} else 'before' if k=='downstairs' else 'old'
    if k!='bring_draft':paper(d,384,717,.96,mode)
    if crossed and k!='bring_draft':
        for j in range(5):line(d,[(332,696+j*19.2),(436,696+j*19.2)],RED,2)
    if k=='bring_draft':
        q=ease(u,.07,.77);px=289+95*q;py=647+70*q
        paper(d,px,py,.96,'old')
        skin='#f0ae7d';line(d,[(296,724),(px-38,py+22)],skin,18);dot(d,px-38,py+22,12,skin)
    if k=='books_wish':
        for j in range(4):
            d.rectangle((76+j*22,289,93+j*22,404),fill=(TEAL,RED,BLUE,GOLD)[j])
    for side in (-1,1):grip(d,*palms[side],1.76,'teacher',side)

def night_write(im,t,u):
    im.paste('#6a7375',(0,0,720,1280));d=ImageDraw.Draw(im)
    d.rectangle((38,163,248,497),fill='#384d63')
    dot(d,191,233,24,'#ebd8a4');d.rectangle((138,164,146,497),fill='#9c987e')
    d.polygon([(518,285),(689,285),(720,888),(221,888)],fill='#b5a279')
    line(d,[(634,773),(623,409)],'#3d564d',12)
    d.polygon([(558,393),(681,393),(662,298),(584,298)],fill='#d7b86c')
    chair(im,335,894,1.72)
    person(im,335,894,'me',1.72,'write','neutral',t*.6,t=t,gaze=.2)
    desk(im,335,894,1.72,'paper')

def meeting(im,k,t,u,v):
    room(im,True);d=ImageDraw.Draw(im)
    # The teacher sits across the table behind the two main speakers.
    chair(im,587,668,.79)
    actor(im,587,668,'teacher',.9,t+.8,eyes=-.8,dip=20,
          nod=.7*sin(pi*ease(u,.1,.8)) if k=='teacher_nod' else 0)
    forward=ease(u,.06,.7) if k=='meeting_start' else 1
    ux,uy=538-16*forward,897-13*forward
    chair(im,ux,uy,1.51)
    writing=k in {'take_notes','photo_detail'}
    speaker=k in {'ask_truth','good_suggestion','anything_else'}
    hand={-1:(-49,-78),1:(32,-78)}
    if writing:hand[1]=(14+3*sin(t*5),-83+1.4*sin(t*8))
    uncle=actor(im,ux,uy,'uncle',1.68,t+.4,dip=25,eyes=-.75,
                lookdown=.8 if writing else .15,jaw=v if speaker else 0,hands=hand)
    chair(im,218,889,1.49)
    shake=5*sin(3*pi*ease(u,.13,.8)) if k=='shake_head' else 0
    read=k in {'read_thanks','read_books','take_notes','look_paper','paper_bottom','unfold'}
    palms=actor(im,218,889,'me',1.54,t,dip=25,mood='worry' if k in {'anything_else','look_paper','shake_head'} else 'neutral',
          eyes=.5,lookdown=.8 if read or k=='shake_head' else .3,tilt=shake,
          jaw=v if k in {'read_thanks','read_books'} else 0,
          hands={-1:(-24,-107),1:(54,-107)})
    bare_table(d,802)
    # Same final sheet; its original complaint is never restored in close-up.
    px,py=242,718
    paper(d,px,py,.91,'final')
    if k=='unfold':
        q=1-ease(u,.08,.73)
        d.polygon([(px,py-71),(px+54*q,py-64),(px+54*q,py+70),(px,py+71)],fill='#d0b78c')
    for side in (-1,1):grip(d,*palms[side],1.54,'me',side)
    d.polygon([(429,747),(555,747),(578,785),(449,785)],fill='#294f4b')
    d.polygon([(434,748),(552,748),(572,778),(453,778)],fill=PAPER)
    line(d,[(498,749),(515,779)],'#b9a07b',1)
    if k in {'take_notes','good_suggestion','anything_else','look_paper','paper_bottom','shake_head','photo_detail'}:
        for j in range(3):line(d,[(512,756+j*6),(551,756+j*6)],'#73644d',1)
    if writing:
        # The nib actually reaches the notebook on the tabletop.
        hx,hy=uncle[1]
        line(d,[(hx+12,hy-19),(hx-11,hy+18)],BLUE,4)
        grip(d,hx,hy,1.68,'uncle',1)

@lru_cache(maxsize=1)
def meeting_photo():
    im=Image.new('RGBA',(720,1280))
    meeting(im,'photo_detail',13.2,.6,.45)
    return im.crop((0,385,720,817))

def bulletin(im,close=False):
    im.paste('#dfceae',(0,0,720,1280));d=ImageDraw.Draw(im)
    d.rectangle((0,680,720,1280),fill='#b8a789')
    if close:
        d.rectangle((29,180,691,772),fill='#9b7953')
        d.rectangle((40,192,680,760),fill=PAPER)
        im.alpha_composite(meeting_photo().resize((608,365),Image.Resampling.LANCZOS),(56,211))
        text(d,360,673,'认真听取学生意见',39,RED)
        return
    d.rectangle((74,110,663,506),fill='#9b7953')
    d.rectangle((85,122,651,494),fill='#ddd0ad')
    d.rectangle((117,145,619,478),fill=PAPER)
    im.alpha_composite(meeting_photo().resize((456,274),Image.Resampling.LANCZOS),(140,151))
    text(d,368,451,'认真听取学生意见',31,RED)
    for x in (131,607):dot(d,x,151,5,TEAL)

def end_corridor(im,k,t,u,v):
    bulletin(im);d=ImageDraw.Draw(im)
    for who,x in (('me',237),('mint',543)):
        speaking=(who=='me' and k=='he_wrote') or (who=='mint' and k in {'did_you','when_repair'})
        mood='worry' if k in {'when_repair','no_answer'} else 'neutral'
        hx=x+44*1.44;hy=896-120*1.44
        hands={1:(44,-119),-1:(-40,-103)}
        if who=='me' and k=='point_notebook':
            q=ease(u,.1,.75);hands[-1]=(-40+124*q,-103-137*q)
        palms=actor(im,x,896,who,1.44,t+(0 if who=='me' else .4),eyes=.8 if who=='me' else -.8,
                    mood=mood,jaw=v if speaking else 0,hands=hands,lookdown=.6 if k=='no_answer' else 0)
        cup(d,hx+14,hy-13,1.04,0)
        grip(d,*palms[1],1.44,who,1)
        if who=='me' and k=='point_notebook':
            px,py=palms[-1]
            dx,dy=476-px,399-py;length=max(1,(dx*dx+dy*dy)**.5)
            line(d,[(px,py),(px+dx/length*23,py+dy/length*23)],'#f0ae7d',9)

def stairs(im,k,t,u):
    im.paste('#ded1b4',(0,0,720,1280));d=ImageDraw.Draw(im)
    d.rectangle((38,167,261,427),fill='#abc2b7')
    d.rectangle((140,167,148,427),fill='#eee0bb')
    text(d,574,205,'一楼',34,TEAL)
    for j in range(11):
        x=40+j*59;y=524+j*37
        d.polygon([(x,y),(x+70,y),(x+70,y+211),(x,y+211)],fill=('#b8a389','#b39c80')[j%2])
        line(d,[(x,y),(x+70,y)],PAPER,4)
    line(d,[(34,405),(697,820)],'#987851',9)
    for j in range(6):line(d,[(53+j*116,417+j*73),(53+j*116,618+j*73)],'#a48b67',5)
    # Both keep going downstairs, carrying visibly empty upright cups.
    q=ease(u)
    base=.0 if k=='empty_cups' else .43
    a=base+.43*q
    for j,who in enumerate(('mint','me')):
        x=180+346*a-119*j;y=608+217*a-75*j
        cup_actor(im,x,y,who,1.15,t+j*.4,eyes=.7,mood='surprise' if k=='stairs_bell' else 'neutral',
                  step=(346*a-119*j)/(79*1.15),stride=(79.,49.5),weight=1)

def paint(im,shot,t,u):
    key=shot['opts']['cut'];k=key[2:];v=shot.get('voice',0);t+=offsets('45').get(key,0)
    if k in {'opening','rule_speak','county_visit','broken','queue','queue_bell','wet_sleeve','check_day','half_cup','right_temperature'}:
        water_scene(im,k,t,u,v)
    elif k in {'public_funds','last_line','repair_request','strike','new_page','thanks','convenient','books_end',
               'point_sentence','add_words','first_floor_words','all_true','paper_bottom'}:
        document(im,k,t,u)
    elif k in {'rule_paper','teacher_reason','selected','bring_draft','reported','still_broken','wait_time','dont_repeat',
               'what_say','teacher_thinks','wish','books_suggest','books_wish','downstairs'}:
        teacher_pair(im,k,t,u,v)
    elif k=='write_page':night_write(im,t,u)
    elif k in {'meeting_start','ask_truth','unfold','teacher_nod','read_thanks','read_books','take_notes',
               'good_suggestion','anything_else','look_paper','shake_head'}:
        meeting(im,k,t,u,v)
    elif k in {'teacher_praise','no_mistake'}:
        room(im,True)
        hold(im,235,890,'me',1.5,t,260,681,lambda d,x,y:paper(d,x,y,.73),r=33,mood='neutral',eyes=.8)
        actor(im,535,890,'teacher',1.74,t+.4,eyes=-.8,jaw=v,hands={-1:(-63,-130)})
    elif k in {'posted_photo','photo_detail','photo_caption'}:
        bulletin(im,close=k!='posted_photo')
        if k=='posted_photo':
            actor(im,106,1155,'mint',1.15,t+.4,eyes=.8)
            actor(im,555,1155,'me',1.15,t,eyes=-.8)
    elif k in {'friend_looks','did_you','point_notebook','he_wrote','when_repair','no_answer'}:
        end_corridor(im,k,t,u,v)
    elif k in {'empty_cups','stairs_bell'}:stairs(im,k,t,u)
    else:raise ValueError(k)
