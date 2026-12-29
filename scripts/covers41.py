"""Wordless illustrations for the two class stories."""
from PIL import ImageDraw
from puppets import person
from acts41 import ball, ballot, star, dot, RED, PAPER, GOLD, GREEN, BLUE, INK, reader, wipe, plane


def paint(im,n):
    d=ImageDraw.Draw(im)
    if n==41:
        dot(d,348,580,310,'#bb8957',18)
        person(im,167,574,'me',1.65,'raise','surprise',.22,gaze=.91)
        person(im,530,574,'teacher',1.42,'give','neutral',.16,True,gaze=-.88)
        d.polygon([(198,418),(252,373),(473,373),(526,418)],'#da7252')
        d.rectangle((198,418,526,574),RED)
        d.rectangle((205,426,519,566),outline='#fcaa51',width=6)
        d.rectangle((263,389,463,399),INK)
        star(d,360,492,52,GOLD)
        for j in range(3):
            x=327+22*j
            y=232+21*j
            ballot(d,x,y,.311,1 if j==2 else 0,False)
            d.line((x-44,y-20,x+44,y-20),GREEN,5)
        d.line((455,305,433,286),'#e5ab83',width=20)
        dot(d,440,289,14,'#e5ab83',16)
        ball(d,132,539,48,.24)
    elif n==42:
        dot(d,357,578,326,'#bb8957',17)
        wipe(im,206,571,1.78,'me',.35,.49,'worry')
        reader(im,526,566,'fat',.2,0,RED,-.32,True)
        for x in (205,526):
            for j in range(10):
                star(d,x+(j%5-2)*41,445+(j//5)*40,19,GOLD)
        plane(d,401,117,.87,BLUE,-.34,1.2)
    elif n in (44,45):
        from covers44 import paint as current
        current(im,n)
    elif n==43:
        from covers43 import paint as current
        current(im,n)
    else:
        raise ValueError(n)
