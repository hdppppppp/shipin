"""The basketball stays usable while permission to use it gradually disappears."""
from functools import lru_cache
from math import sin,cos,pi
from pathlib import Path
import json,os
from PIL import Image,ImageDraw
from stage44 import (actor,hold,room,offsets,basketball,ballbag,INK,PAPER,TEAL,RED,
                     GOLD,BLUE,text,line,dot,ease,grip,person,chair,desk,bare_table,writing_hand)
from acts43 import table_surface
from stage41 import to_camera

CUTS = {
 'b_opening','b_everyone','b_liability','b_volunteer','b_wait_before','b_new_hope',
 'b_bag_name','b_name_thicken','b_first_borrow','b_bag_open','b_run_out',
 'b_return_ball','b_scuff','b_teacher_rub','b_warning','b_ask_price','b_eighty',
 'b_pocket','b_share_cost','b_return_to_me','b_responsible','b_follow_court',
 'b_iron_fear','b_flower_fear','b_under_hoop','b_hands_up','b_blocked',
 'b_move_aside','b_rim_hit','b_heart','b_rain_refuse','b_stones_refuse',
 'b_broom_arrives','b_sweep_offer','b_look_broom','b_wind_excuse','b_no_visitors',
 'b_lap_ball','b_window_wait','b_term_check','b_worn_other','b_fine_texture',
 'b_teacher_lift','b_praise','b_applause','b_offer_bag','b_not_accept',
 'b_next_term','b_last_visit','b_last_request','b_outstretched','b_bag_on_desk',
 'b_half_open','b_hands_drop','b_look_down','b_knot'
}

@lru_cache(maxsize=4)
def court_plate(rain=False):
    im=Image.new('RGBA',(720,1280),'#d8debd');d=ImageDraw.Draw(im)
    d.rectangle((0,0,720,191),'#c4d6c7')
    for j in range(6):
        x=j*143-30
        d.rectangle((x,111,x+100,394),'#cfbe96')
        for a in range(3):
            for b in range(3):d.rectangle((x+12+a*27,139+b*65,x+29+a*27,181+b*65),'#8dafa5')
    d.rectangle((0,396,720,1280),'#9caa8b' if not rain else '#879a90')
    for y in (730,1140):line(d,[(0,y),(720,y)],'#ded8b6',4)
    d.ellipse((-206,613,920,1387),outline='#d4d2b0',width=4)
    # The same right flower bed and central basket remain across every court cut.
    d.rectangle((590,393,720,515),'#9f6951')
    for j in range(5):
        x=603+j*29;line(d,[(x,398),(x-7,333)],'#66865b',4)
        dot(d,x-7,330,13,('#d8a56e','#a95c4a')[j%2])
    line(d,[(320,213),(320,699)],'#63695b',15)
    d.rectangle((236,211,459,359),'#b5926d')
    d.rectangle((245,220,450,350),PAPER)
    d.rectangle((307,279,400,339),outline='#ad5b41',width=5)
    d.ellipse((301,340,406,365),outline='#ad5b41',width=7)
    for j in range(6):
        x=309+j*17
        line(d,[(x,360),(326+(x-309)*.57,423)],'#e0d9bb',2)
    line(d,[(327,421),(380,421)],'#e0d9bb',2)
    if rain:
        for j in range(33):
            x=(j*137)%720;y=(j*181)%990
            line(d,[(x,y),(x-8,y+31)],'#b6d2cc',2)
        for x,y in ((98,797),(590,812),(438,1068)):
            d.ellipse((x-60,y-7,x+60,y+7),fill='#a8bbb0')
    return im

def court(im,rain=False):im.paste(court_plate(rain))

def game(im,k,t,u,v):
    court(im);d=ImageDraw.Draw(im)
    if k in {'wait_before','window_wait'}:
        # View from the waiting group, with the neighbouring class already playing.
        for j,who in enumerate(('red','mint')):
            x=272+199*j+21*sin(t*.7+j)
            actor(im,x,655,who,.82,t+j,eyes=-.5 if j else .6,step=t*.32)
        bx=365+87*sin(t*.65);by=528-42*abs(sin(t*1.3))
        basketball(d,bx,by,25)
        for j,who in enumerate(('boy','me','girl') if k=='wait_before' else ('boy','girl')):
            actor(im,127+j*137,871,who,1.13,t+j*.3,mood='neutral',eyes=.8)
        if k=='window_wait':
            # This is the same classroom window, now looking out through its frame.
            d.rectangle((0,0,42,1280),fill='#96724f');d.rectangle((678,0,720,1280),fill='#96724f')
            d.rectangle((0,897,720,918),fill='#c19a66')
        return
    if k=='run_out':
        q=ease(u);x=221+291*q;y=839-35*q;s=1.35
        hold(im,x,y,'boy',s,t,x+23,y-177,lambda d,a,b:basketball(d,a,b,43),
             r=43,mood='happy',eyes=.8,step=(x-221)/(79*s),weight=1-ease(u,.83,1))
        person(im,119+236*q,870-28*q,'me',1.24,'run','happy',q*2.1,t=t,gaze=.8,voice=0)
        return
    if k in {'follow_court','iron_fear','flower_fear'}:
        actor(im,156,875,'me',1.49,t,mood='worry',eyes=.7,
              hands={1:(57,-130)})
        actor(im,528,843,'boy',1.32,t+.4,mood='happy',eyes=-.6,
              hands={-1:(-61,-170),1:(36,-175)})
        actor(im,378,692,'girl',.91,t+.8,mood='happy',eyes=.6,
              hands={1:(65,-175),-1:(-42,-174)})
        if k=='follow_court':bx,by=463,643
        elif k=='iron_fear':
            q=ease(u,.04,.91);bx=491-123*q;by=566-285*sin(pi*q)
        else:
            q=ease(u,.03,.91);bx=388+218*q;by=554-135*sin(pi*q)
        basketball(d,bx,by,35,True)
        return
    if k in {'under_hoop','hands_up','blocked','move_aside','rim_hit','heart'}:
        raised=k not in {'under_hoop','heart'}
        q=ease(u,.12,.74) if k=='hands_up' else 1 if raised else 0
        if k=='rim_hit':q=1-ease(u,.35,.85)
        shift=ease(u,.06,.8) if k=='move_aside' else 1 if k in {'rim_hit','heart'} else 0
        x=341-161*shift
        actor(im,x,861,'me',1.49,t,mood='surprise' if k in {'rim_hit','heart'} else 'worry',
              eyes=.85,lookdown=.5 if k=='heart' else 0,
              hands={-1:(-43-10*q,-116-111*q),1:(43+10*q,-116-111*q)},
              step=(341-x)/(79*1.49) if k=='move_aside' else None,weight=sin(pi*shift) if k=='move_aside' else 1)
        if k in {'rim_hit','heart'}:
            if k=='rim_hit':
                out=ease(u,.015,.13);up=ease(u,.13,.29)
                fly=ease(u,.31,.62);drop=ease(u,.62,.96)
                if u<.31:bx,by=506+131*out,647-175*up
                elif u<.62:bx,by=637-256*fly,472-127*fly-158*sin(pi*fly)
                else:bx,by=381+52*drop,345+480*drop-54*sin(pi*drop)
                carry=u<.31
                lower=ease(u,.43,.84)
                aim=(637,472)
                if carry:aim=(bx,by)
                hands={i:((aim[0]+i*31-536)/1.32*(1-lower)+i*43*lower,
                          (aim[1]+14-849)/1.32*(1-lower)-98*lower) for i in (-1,1)}
                palms=actor(im,536,849,'boy',1.32,t+.3,mood='neutral',eyes=-.7,hands=hands)
            else:
                bx,by=433,825-18*sin(pi*ease(u,.02,.7))
                carry=False
                palms=actor(im,536,849,'boy',1.32,t+.3,mood='neutral',eyes=-.7,
                            hands={-1:(-43,-98),1:(43,-98)})
            basketball(d,bx,by,36,True)
            if carry:
                for i in (-1,1):grip(d,*palms[i],1.32,'boy',i)
            if k=='rim_hit' and .58<u<.69:
                pulse=sin(pi*ease(u,.58,.69))
                for j in (-1,1):line(d,[(354+j*68,348),(354+j*(68+20*pulse),337)],GOLD,4)
            if k=='heart':
                for j in range(2):d.arc((x-66-j*9,595-j*11,x+64+j*9,720+j*9),-60,60,fill='#cf9963',width=2)
        else:
            hold(im,536,849,'boy',1.32,t+.3,506,647,
                 lambda d,a,b:basketball(d,a,b,39,True),r=39,eyes=-.8,jaw=v if k=='blocked' else 0)
        return
    raise ValueError(k)

def school_pair(im,k,t,u,v):
    room(im);d=ImageDraw.Draw(im)
    ball_x=330;ball_y=686;lift=0
    if k=='teacher_rub':
        take=ease(u,.65,.96);ball_x=330+114*take;ball_y=686-7*take
    elif k in {'warning','ask_price','eighty','share_cost'}:ball_x,ball_y=444,679
    elif k=='return_to_me':
        q=ease(u,.12,.76);ball_x,ball_y=444-114*q,679+7*q
    me_owns=k in {'return_ball','scuff','responsible'}
    if k=='teacher_rub':me_owns=u<.84
    if k=='return_to_me':me_owns=u>.62
    mehands={-1:(-44,-98),1:(55,-104)}
    teachhands={-1:(-46,-99),1:(45,-105)}
    anchors={-1:(ball_x-35,ball_y+13),1:(ball_x+35,ball_y+13)}
    if me_owns:mehands={i:((px-222)/1.57,(py-879)/1.57) for i,(px,py) in anchors.items()}
    else:teachhands={i:((px-534)/1.73,(py-879)/1.73) for i,(px,py) in anchors.items()}
    if k=='teacher_rub':
        rub=sin(3*pi*ease(u,.08,.65))
        teachhands[-1]=((ball_x+17+9*rub-534)/1.73,(ball_y-12-879)/1.73)
        keep=1-ease(u,.79,.98);take=ease(u,.57,.9)
        for i,rest in ((-1,(-44,-98)),(1,(55,-104))):
            end=((anchors[i][0]-222)/1.57,(anchors[i][1]-879)/1.57)
            mehands[i]=tuple(a+(b-a)*keep for a,b in zip(rest,end))
        end=((anchors[1][0]-534)/1.73,(anchors[1][1]-879)/1.73)
        teachhands[1]=tuple(a+(b-a)*take for a,b in zip((45,-105),end))
    if k=='return_to_me':
        catch=ease(u,.16,.61);leave=ease(u,.66,.96)
        for i,rest in ((-1,(-44,-98)),(1,(55,-104))):
            end=((anchors[i][0]-222)/1.57,(anchors[i][1]-879)/1.57)
            mehands[i]=tuple(a+(b-a)*catch for a,b in zip(rest,end))
        for i,rest in ((-1,(-46,-99)),(1,(45,-105))):
            start=((anchors[i][0]-534)/1.73,(anchors[i][1]-879)/1.73)
            teachhands[i]=tuple(a+(b-a)*leave for a,b in zip(start,rest))
    palms=actor(im,222,879,'me',1.57,t,mood='worry',eyes=.8,jaw=v if k in {'ask_price','share_cost'} else 0,hands=mehands)
    companion='boy' if k in {'return_ball','scuff'} else 'teacher'
    teacher=actor(im,534,879,companion,1.73 if companion=='teacher' else 1.53,t+.4,eyes=-.8,
                  jaw=v if k in {'warning','eighty','responsible','scuff'} else 0,hands=teachhands)
    basketball(d,ball_x,ball_y,43,True)
    for i in (-1,1):
        if k in {'teacher_rub','return_to_me'}:
            grip(d,*palms[i],1.57,'me',i);grip(d,*teacher[i],1.73,'teacher',i)
        else:grip(d,*(palms if me_owns else teacher)[i],1.57 if me_owns else 1.73,'me' if me_owns else 'teacher',i)
    if k=='eighty':
        d.rounded_rectangle((333,300,500,376),9,fill=PAPER)
        text(d,417,339,'80 元',42,RED)

def detail(im,k,t,u):
    d=table_surface(im)
    if k in {'bag_name','name_thicken','bag_open','half_open','knot'}:
        if k in {'bag_name','name_thicken'}:
            ballbag(d,352,625,2.65,0,True,True,ease(u,.12,.72) if k=='bag_name' else 1)
            if k=='bag_name':
                q=ease(u,.1,.76);x=291+110*q;y=637+7*sin(4*pi*q)
                writing_hand(d,x,y,s=.9)
            else:
                q=ease(u,.13,.7);x=391;y=627+27*q
                line(d,[(391,627),(x,y)],INK,5)
                writing_hand(d,x,y,s=.9)
            return
        # Overhead close-up uses the same bag and a single pair of connected wrists.
        q=ease(u,.1,.78)
        opening=q if k=='bag_open' else .5*q if k=='half_open' else .5*(1-q)
        ballbag(d,353,642,2.15,opening,k=='knot' and q>.65,True)
        neck=642-72*2.15
        for side in (-1,1):
            px=353+side*(36+67*opening);py=neck+4+17*q
            skin='#f0ae7d'
            line(d,[(353+side*206,1350),(px+side*62,py+115),(px,py)],skin,40)
            line(d,[(353+side*206,1350),(353+side*179,1064)],'#d99922',57)
            dot(d,px,py,26,skin,21)
            line(d,[(px-side*12,py+5),(353+side*18,neck+6)],skin,12)
        return
    if k in {'scuff_detail','fine_texture','worn_other'}:
        basketball(d,359,589,204,k!='worn_other',k=='worn_other')
        return
    if k=='pocket':
        d.rectangle((119,204,611,551),fill='#33405b')
        line(d,[(219,255),(219,422),(270,472),(456,422),(456,255)],'#778397',5)
        d.rounded_rectangle((130,588,352,731),9,fill='#c7b28b',outline='#937a59',width=3)
        text(d,241,641,'伍圆',42,TEAL)
        text(d,241,698,'5 元',25,TEAL)
        for x,word,small,r in ((447,'壹圆','1 元',51),(586,'伍角','5 角',43)):
            dot(d,x,665,r,'#c39848');dot(d,x,665,r-6,'#dfbb6a')
            text(d,x,654,word,24,INK);text(d,x,686,small,17,INK)
        text(d,360,818,'六块五',46,RED)
        return
    raise ValueError(k)

def refusal(im,k,t,u,v):
    room(im);d=ImageDraw.Draw(im)
    rain=k=='rain_refuse'
    if rain:
        d.rectangle((42,181,220,542),fill='#9eb9b4')
        for j in range(15):
            x=47+(j*37)%164;y=191+(j*61+round(t*72))%322
            line(d,[(x,y),(x-3,y+15)],'#d9e4d7',2)
    hold(im,236,879,'me',1.59,t,252,699,lambda d,x,y:ballbag(d,x,y,.84),r=40,
         mood='worry',eyes=.78,jaw=v if k in {'rain_refuse','stones_refuse','wind_excuse'} else 0)
    broom=k in {'broom_arrives','sweep_offer','look_broom','wind_excuse'}
    if broom:
        x=591-46*ease(u,.04,.75) if k=='broom_arrives' else 545
        person(im,x,874,'mint',1.45,'hold','neutral',t*.3,prop='broom',t=t,voice=v if k=='sweep_offer' else 0,gaze=-.8)
    else:actor(im,551,875,'boy',1.47,t+.4,mood='sad',eyes=-.8)
    if k=='stones_refuse':
        for j in range(4):d.polygon([(458+j*23,1083),(467+j*23,1070),(479+j*23,1086)],fill='#8b8370')

def inspection(im,k,t,u,v):
    room(im,True);d=ImageDraw.Draw(im)
    # Classmates occupy the back row throughout the same inspection scene.
    for j,who in enumerate(('boy','girl')):
        person(im,78+535*j,674,who,.71,'clap' if k=='applause' else 'sit',
               'happy',t*1.3 if k=='applause' else t*.2,t=t,voice=0)
    if k in {'term_check','teacher_lift','praise','applause'}:
        lift=ease(u,.12,.78) if k=='teacher_lift' else 1 if k in {'praise','applause'} else 0
        cx,cy=498-95*lift,667-120*lift
        hold(im,520,882,'teacher',1.72,t+.4,cx,cy,
             lambda d,x,y:basketball(d,x,y,47,True),r=47,eyes=-.7,jaw=v if k=='praise' else 0)
        chair(im,218,880,1.44)
        hold(im,218,880,'me',1.55,t,291,704,
             lambda d,x,y:ballbag(d,x,y,.83,1,False),r=43,mood='happy',eyes=.8,dip=29)
        return
    # The teacher returns the inspected ball into the open bag before it is offered.
    is_offer=k=='offer_bag'
    rise=ease(u,.42,.7) if is_offer else 1
    offer=ease(u,.51,.93) if is_offer else 1
    insert=ease(u,.055,.41) if is_offer else 1
    close=ease(u,.4,.57) if is_offer else 1
    chair(im,218,880,1.44)
    bx,by=291+62*offer,704-32*rise
    cx,cy=403+(bx-403)*insert,547+(by+20-547)*insert
    release=ease(u,.37,.59) if is_offer else 1
    teacher_hands={}
    for i,rest in ((-1,(-43,-96)),(1,(43,-96))):
        start=((cx+i*38-520)/1.72,(cy+18-882)/1.72)
        teacher_hands[i]=tuple(a+(b-a)*release for a,b in zip(start,rest))
    teacher=actor(im,520,882,'teacher',1.72,t+.4,eyes=-.8,
          jaw=v if k=='next_term' else 0,hands=teacher_hands,lookdown=.4*(1-release))
    if is_offer and insert<1:
        layer=Image.new('RGBA',im.size);basketball(ImageDraw.Draw(layer),cx,cy,47,True)
        if insert>.5:layer.paste((0,0,0,0),(0,round(by-58),720,1280))
        im.alpha_composite(layer)
    hold(im,218,880,'me',1.55,t,bx,by,
         lambda d,x,y:ballbag(d,x,y,.83,1-close,close>.94),r=43,
         mood='happy' if is_offer else 'worry',eyes=.8,dip=29*(1-rise))
    if is_offer and release<1:
        for i in (-1,1):grip(d,*teacher[i],1.72,'teacher',i)

@lru_cache(maxsize=1)
def knot_seconds():
    source=Path(os.getenv('CAMPUS_44_TIMING','build/check/timing.json'))
    if source.is_file():
        cue=json.loads(source.read_text('utf8'))[-1]
        return max(.6,cue['end']/60)
    return 2.

def ending(im,k,t,u,v,action=None):
    room(im,True);d=ImageDraw.Draw(im)
    chair(im,219,900,1.5)
    boyx=609-62*ease(u,.03,.82) if k=='last_visit' else 547
    reach=ease(u,.1,.78) if k=='outstretched' else 1 if k in {'bag_on_desk','half_open'} else 0
    if k=='hands_drop':reach=1-ease(u,.2,.85)
    actor(im,boyx,892,'boy',1.43,t+.4,mood='sad' if k in {'hands_drop','look_down','knot'} else 'neutral',
          eyes=-.8,jaw=v if k=='last_request' else 0,
          hands={-1:(-43-27*reach,-97-36*reach),1:(40-67*reach,-97-36*reach)},
          step=(609-boyx)/(79*1.43) if k=='last_visit' else None,weight=1-ease(u,.65,1) if k=='last_visit' else 1)
    q=ease(u,.08,.73) if k=='bag_on_desk' else 1 if k in {'half_open','hands_drop','look_down','knot'} else 0
    bx,by=271+73*q,726-16*q
    phase=action if action is not None else u
    hq=ease(u,.38,.85) if k=='half_open' else 1 if k in {'hands_drop','look_down'} else 1-ease(phase,.06,.88) if k=='knot' else 0
    knot=k not in {'half_open','hands_drop','look_down','knot'} or k=='knot' and phase>.86
    reach=ease(u,.04,.35) if k=='half_open' else 1 if k in {'hands_drop','look_down','knot'} else 0
    hand_y=by+12-69*reach
    span=33-10*reach+16*hq
    palms=actor(im,219,900,'me',1.5,t,mood='worry',eyes=.65 if k in {'last_visit','last_request','outstretched'} else .2,
          dip=24,lookdown=.7 if q else .3,
          hands={-1:((bx-span-219)/1.5,(hand_y-900)/1.5),1:((bx+span-219)/1.5,(hand_y-900)/1.5)},
          table=lambda:bare_table(ImageDraw.Draw(im),788))
    ballbag(d,bx,by,.93,.5*hq,knot,True)
    for side in (-1,1):grip(d,*palms[side],1.5,'me',side)

def paint(im,shot,t,u):
    key=shot['opts']['cut'];k=key[2:];v=shot.get('voice',0)
    action=min(1,t/knot_seconds()) if k=='knot' else None
    t+=offsets('44').get(key,0)
    if k in {'wait_before','window_wait','run_out','follow_court','iron_fear','flower_fear',
             'under_hoop','hands_up','blocked','move_aside','rim_hit','heart'}:
        game(im,k,t,u,v)
    elif k in {'bag_name','name_thicken','bag_open','pocket','worn_other','fine_texture'}:
        detail(im,k,t,u)
    elif k in {'return_ball','scuff','teacher_rub','warning','ask_price','eighty','share_cost','return_to_me','responsible'}:
        school_pair(im,k,t,u,v)
    elif k in {'rain_refuse','stones_refuse','broom_arrives','sweep_offer','look_broom','wind_excuse'}:
        refusal(im,k,t,u,v)
    elif k in {'term_check','teacher_lift','praise','applause','offer_bag','not_accept','next_term'}:
        inspection(im,k,t,u,v)
    elif k in {'last_visit','last_request','outstretched','bag_on_desk','half_open','hands_drop','look_down','knot'}:
        ending(im,k,t,u,v,action)
        if k in {'half_open','knot'}:to_camera(im,1.35,350,650)
    elif k in {'no_visitors','lap_ball'}:
        room(im);chair(im,356,888,1.7)
        hold(im,356,888,'me',1.7,t,357,754,lambda d,x,y:basketball(d,x,y,49,True),
             r=49,mood='sad',eyes=-.7,dip=25)
    elif k=='first_borrow':
        room(im)
        hold(im,229,881,'me',1.49,t,260,705,lambda d,x,y:ballbag(d,x,y,.88),r=43,mood='happy',eyes=.8)
        for j,who in enumerate(('boy','girl')):actor(im,482+142*j,879-j*14,who,1.22,t+.4+j,eyes=-.8,mood='happy')
    else:
        room(im);d=ImageDraw.Draw(im)
        if k in {'opening','everyone','liability','volunteer'}:
            hold(im,521,879,'teacher',1.66,t+.4,487,660,lambda d,x,y:basketball(d,x,y,48),r=48,eyes=-.7)
            q=ease(u,.1,.78) if k=='volunteer' else 0
            actor(im,219,879,'me',1.54,t,mood='happy',eyes=.8,
                  hands={1:(48+23*q,-103-193*q)})
            if k=='liability':
                d.rounded_rectangle((264,296,459,375),8,fill=PAPER)
                text(d,362,336,'保管员负责',31,RED)
        elif k=='new_hope':
            hold(im,358,881,'me',1.86,t,360,641,lambda d,x,y:basketball(d,x,y,61),r=61,mood='happy',eyes=.2)
        else:raise ValueError(k)
