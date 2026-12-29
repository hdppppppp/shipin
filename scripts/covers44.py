"""Wordless, separately composed cover illustrations for episodes 44 and 45."""
from PIL import ImageDraw
from stage44 import actor,hold,basketball,ballbag,cup,paper,grip,TEAL,PAPER,RED,INK,line,dot

def paint(im,n):
    d=ImageDraw.Draw(im)
    if n==44:
        # The reaching child is outside the closed loop of the bag cord.
        actor(im,519,575,'boy',1.25,.62,mood='sad',eyes=-.8,
              hands={-1:(-75,-130),1:(-44,-126)})
        hold(im,204,578,'me',1.58,.22,265,417,
             lambda d,x,y:ballbag(d,x,y,1.17),r=49,mood='worry',eyes=.8)
        d.ellipse((426,89,626,143),outline='#a58053',width=6)
        for j in range(6):line(d,[(439+j*31,135),(469+j*17,205)],'#b8a075',3)
    elif n==45:
        from acts45 import dispenser
        dispenser(d,586,570,1.05,True)
        # The crossed draft lies between the child's full page and the listening adult.
        actor(im,469,576,'uncle',1.42,.52,eyes=-.8,
              hands={-1:(-67,-133),1:(34,-111)})
        hold(im,183,576,'me',1.52,.23,225,387,lambda d,x,y:paper(d,x,y,1.0,'final'),
             r=39,mood='worry',eyes=.8)
        paper(d,355,136,1.04,'old')
        for j in range(5):line(d,[(303,113+j*20.8),(407,113+j*20.8)],RED,3)
        # An empty cup sits at the child's feet, retaining the concrete unmet need.
        cup(d,108,566,1.45,0)
    else:raise ValueError(n)
