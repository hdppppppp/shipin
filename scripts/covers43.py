"""The unsigned third line and the chair that still needs repair."""
from PIL import ImageDraw
from stage41 import pose,grip
from acts43 import broken_seat,pencil,RED,PAPER,TEAL,INK,pupil
from acts09 import star


def paint(im,n):
    if n!=43: raise ValueError(n)
    d=ImageDraw.Draw(im)
    broken_seat(d,606,569,.96)
    palms=pupil(im,172,574,'me',1.53,.22,mood='worry',eyes=.8,badge=True,
                 hands={1:(58,-108),-1:(-48,-100)})
    d.polygon([(236,222),(511,222),(532,524),(223,524)],fill='#315e56')
    d.polygon([(246,234),(500,234),(516,508),(238,508)],fill=PAPER)
    for j in range(3):
        y=314+67*j
        d.rounded_rectangle((268,y-17,478,y+22),4,outline='#bca47c',width=3)
        if j<2:
            d.line([(307,y),(321,y+12),(353,y-9)],TEAL,7)
    # The third box stays empty; the only armband is still on the child's sleeve.
    x,y=palms[1]
    pencil(d,x+15,y+32,.83,-.3)
    grip(d,x,y,1.53,'me',1)
