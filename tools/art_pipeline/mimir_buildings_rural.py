"""Simple rural buildings; all functional silhouettes are modeled."""
from math import sin, cos, pi
from mimir_building_kit import shell, roof, stone_base, wood, dark, stone, straw, iron, moss, cloth, tar, bark, line, deck


def _post(b, x, y, h=.95):
    b.rock((x,y,.105),(.21,.21,.23),stone,.84)
    b.stick((x,y,.155),(x+.017,y-.008,h),.073,.055,dark,.93,8)


def _rails(b,a,c,heights=(.32,.62)):
    ax,ay=a;cx,cy=c
    for j,z in enumerate(heights):
        b.stick((ax,ay,z),(cx,cy,z+.026*(-1)**j),.056,.049,wood,.87+j*.04,7)


def animalpen(b):
    """Two-rail enclosure, usable diagonal-braced gate, and a sheltered trough."""
    xl,xr,yf,yb=-1.96,1.96,-1.55,1.56
    for x in (xl,xr):
        ys=(yf,-.48,.51,yb)
        for y in ys:
            _post(b,x,y)
        for a,c in zip(ys,ys[1:]):
            _rails(b,(x,a),(x,c))
    for y,xs in ((yb,(xl,-.64,.64,xr)),(yf,(xl,-.84,.20,1.10,xr))):
        for x in xs[1:-1]:
            _post(b,x,y,.99 if y==yf and x in (-.84,.20) else .92)
        for a,c in zip(xs,xs[1:]):
            if y==yf and a==-.84:
                continue
            _rails(b,(a,y),(c,y))
    # Distinguishable gate leaf inset between its two uprights.
    gl,gr=-.763,.119
    yy=yf-.013
    for x in (gl,gr):
        b.prism((x,yy,.48),(.081,.086,.68),dark,.95,grain=2)
    for z in (.28,.71):
        b.prism(((gl+gr)*.5,yy,z),(gr-gl,.071,.095),wood,.92,grain=0)
    b.stick((gl,yy-.053,.30),(gr,yy-.053,.695),.039,.034,wood,.83,7)
    for z in (.29,.69):
        b.prism((gl-.035,yy-.062,z),(.195,.026,.039),iron,.85)
    b.prism((gr+.033,yy-.068,.61),(.163,.036,.045),iron,.80)
    b.prism((gr+.021,yy-.089,.69),(.038,.061,.124),dark,.86)
    # Lean-to inside back fence: dedicated four posts, high open front, low boarded rear.
    xa,xb=-1.73,-.18
    ya,yc=.38,1.35
    for x in (xa,xb):
        for y,h in ((ya,1.55),(yc,1.17)):
            _post(b,x,y,h)
        b.stick((x,ya,1.53),(x,yc,1.15),.064,.058,dark,.89,7)
        b.stick((x,ya,.90),(x,ya+.32,1.405),.041,.040,dark,.84,6)
    b.prism(((xa+xb)*.5,ya,1.515),(1.77,.11,.12),dark,.87,grain=0)
    b.prism(((xa+xb)*.5,yc,1.143),(1.77,.11,.12),dark,.84,grain=0)
    for i in range(9):
        x=xa+.09+i*(xb-xa-.18)/8
        b.prism((x,yc,.568),(.153,.078,.963),wood,.74+.10*sin(i*2.1),grain=2)
    # Small continuous thatch strips. Each band has an exposed irregular apron edge.
    ymin,ymax=.18,1.53
    def rz(y):
        return 1.55-.39*(y-ya)
    for j in range(5):
        ya0=ymax-(j+1)*(ymax-ymin)/5
        yb0=ymax-j*(ymax-ymin)/5
        for i in range(12):
            x0=xa-.19+i*(xb-xa+.38)/12
            x1=xa-.19+(i+1)*(xb-xa+.38)/12
            y0=ya0-.015*sin(i*7.13+j*4.6)
            y1=ya0-.015*sin((i+1)*7.13+j*4.6)
            pts=[(x0,y0,rz(y0)+.047),(x1,y1,rz(y1)+.047),
                 (x1,yb0,rz(yb0)+.072),(x0,yb0,rz(yb0)+.072)]
            b.q(pts,straw,.93+.07*sin(i*1.6+j),[(i*.15,j*.22),((i+1)*.15,j*.22),((i+1)*.15,(j+1)*.22),(i*.15,(j+1)*.22)])
            b.q([pts[2],pts[3],(x0,yb0,rz(yb0)+.011),(x1,yb0,rz(yb0)+.011)],straw,.75)
    b.q([(xa-.18,ymin,rz(ymin)+.021),(xa-.18,ymax,rz(ymax)+.021),
         (xb+.18,ymax,rz(ymax)+.021),(xb+.18,ymin,rz(ymin)+.021)],dark,.72)
    # Open trough low under canopy; plate stays well inside its walls.
    tx=-.96; ty=.91
    for x in (tx-.54,tx+.54):
        b.prism((x,ty,.17),(.12,.48,.25),dark,.87,grain=2)
    b.prism((tx,ty,.254),(1.31,.356,.07),dark,.80,grain=0)
    for y in (ty-.205,ty+.205):
        b.prism((tx,y,.365),(1.40,.058,.218),wood,.89,grain=0)
    for x in (tx-.671,tx+.671):
        b.prism((x,ty,.365),(.059,.356,.218),wood,.91,grain=1)
    for k in range(8):
        xx=tx-.54+.147*k
        b.stick((xx,ty-.093,.296),(xx+.14,ty+.105,.317),.017,.013,straw,.78+(.04*k),5)


def hunter(b):
    """Squat cabin, short porch and a separate working hide frame."""
    w,d=2.22,2.52
    shell(b,w,d,1.63,.94,wall=wood,roofmat=straw,door=-.31,base=.30,over=.25,window=True,rear=False)
    # Raised plank step, fitted to footprint with continuous footing below grade.
    for x in (-.61,-.01):
        b.prism((x,-1.49,.105),(.112,.32,.19),dark,.85,grain=1)
    # Low original-looking rubble on the east sill, not a surrounding scatter carpet.
    for j in range(5):
        y=-.89+j*.37
        b.rock((1.25,y,.105),(.24,.28,.165),stone,.79+.10*sin(j*2))
        if j%3==1:
            b.rock((1.28,y+.034,.163),(.165,.18,.064),moss,.78)
    # Rack set visibly beyond the side wall. Two full-height posts and bracing.
    rx=1.72
    for y in (-.88,.52):
        _post(b,rx,y,1.23)
    b.stick((rx,-.97,1.17),(rx,.61,1.17),.055,.047,dark,.87,7)
    b.stick((rx,-.96,.44),(rx,.61,.44),.044,.04,dark,.81,7)
    for y in (-.82,.47):
        b.stick((rx,y,.22),(rx+.32,y,.09),.035,.031,wood,.83,6)
    # Dull hide with a deliberately asymmetrical outline, cap with reversed triangles.
    p=[(1.738,-.63,1.101),(1.790,-.27,1.050),(1.754,.05,1.08),(1.724,.29,1.105),
       (1.774,.17,.95),(1.727,.25,.74),(1.755,.10,.58),(1.727,-.16,.625),
       (1.757,-.42,.56),(1.738,-.56,.72),(1.789,-.47,.91)]
    center=(1.786,-.16,.86)
    for i,a in enumerate(p):
        q=p[(i+1)%len(p)]
        uv=[(.5,.5),((a[1]+.67)/1.0,(a[2]-.56)/.55),((q[1]+.67)/1.0,(q[2]-.56)/.55)]
        v=[center,a,q]
        tint=.72+.12*sin(i*.85)
        b.add(v,(0,1,2),bark,tint,uv)
        b.add([(x-.010,y,z) for x,y,z in v],(0,2,1),bark,tint*.92,list(uv))
    for j in (0,3):
        x,y,z=p[j]
        b.stick((rx,y,1.171),(x,y,z),.009,.008,cloth,.74,5)
    for j in (6,8):
        x,y,z=p[j]
        b.stick((rx,y,.438),(x,y,z),.010,.008,cloth,.74,5)
    # Small firewood pile further back, outside the masonry and away from the hide.
    for y in (.90,1.22):
        b.prism((1.58,y,.090),(.43,.055,.091),dark,.75,grain=0)
    for row,N in enumerate((3,2)):
        for j in range(N):
            y=1.06+(j-(N-1)/2)*.126
            z=.184+.10*row
            b.stick((1.385,y,z),(1.765+.056*sin((j+row)*2.6),y+.019,z+.017),.052,.057,bark,.86+.05*sin(j),6)
