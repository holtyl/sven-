"""Simple rural buildings; all functional silhouettes are modeled."""
from math import sin, cos, pi
from random import Random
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
    # Full, inset hinged leaf with vertical split boards and a triangular brace.
    # Leaf left/right ends remain clear of the roughly .14 m gate-post diameters.
    gl,gr=-.749,.107
    yy=yf-.038
    for j in range(8):
        x=gl+(gr-gl)*(j+.5)/8
        high=.783+.020*sin(j*2.06)+.009*sin(j*7.1)
        low=.163+.012*sin(j*4.7)
        b.prism((x,yy,(high+low)*.5),((gr-gl)/8-.007,.061,high-low),wood,.76+.22*(.5+.5*sin(j*3.13)),grain=2,taper=.018)
    for z in (.267,.691):
        b.prism(((gl+gr)*.5,yy-.042,z),(gr-gl-.013,.050,.090),dark,.94,grain=0)
    # Proper diagonal follows hinge-bottom toward latch-top, keyed into both rails.
    # A square-edged weathered bar projects slightly from the gate framework.
    from math import hypot
    A=(gl+.048,.283);C=(gr-.052,.674)
    h0=hypot(C[0]-A[0],C[1]-A[1]);nx=-(C[1]-A[1])*.045/h0;nz=(C[0]-A[0])*.045/h0
    yf0=yy-.073;yr0=yy-.039
    rail=[(A[0]+nx,A[1]+nz),(A[0]-nx,A[1]-nz),(C[0]-nx,C[1]-nz),(C[0]+nx,C[1]+nz)]
    for y in (yf0,yr0):
        b.q([(x,y,z) for x,z in rail],dark,.83,reverse=y==yr0)
    for j,(x,z) in enumerate(rail):
        u,v=rail[(j+1)%4]
        b.q([(x,yf0,z),(x,yr0,z),(u,yr0,v),(u,yf0,v)],dark,.77)
    for z in (.269,.691):
        # Two dark iron straps, pivot knuckles, and visible pins on each brace.
        b.prism((gl+.097,yy-.080,z),(.306,.030,.045),iron,.93,grain=0,taper=.16)
        b.stick((gl-.059,yy-.083,z-.045),(gl-.059,yy-.083,z+.046),.029,.026,iron,.96,9)
        b.prism((-.852,yy-.030,z),(.083,.074,.044),iron,.89)
        for dx in (.025,.192):b.rock((gl+dx,yy-.097,z),(.025,.028,.025),iron,.97)
    b.prism((gr+.023,yy-.081,.578),(.193,.032,.054),iron,.89,grain=0)
    b.prism((.212,yy-.039,.585),(.070,.092,.086),dark,.79)
    b.prism((.200,yy-.092,.595),(.056,.041,.056),iron,.90)
    b.stick((gr-.092,yy-.098,.579),(gr-.092,yy-.128,.634),.017,.016,iron,.92,7)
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

    # Earth-level spilled straw on the lee of the feeder, and moss at damp feet.
    rng=Random(140)
    for cx,cy,count in ((-1.31,.36,13),(-.83,.29,9),(-.47,.46,12)):
        for j in range(count):
            x=cx+rng.uniform(-.13,.13); y=cy+rng.uniform(-.102,.102)
            a=rng.uniform(0,2*pi); length=rng.uniform(.052,.151)
            b.stick((x,y,.073),(x+length*cos(a),y+length*sin(a),rng.uniform(.084,.113)),
                    rng.uniform(.007,.013),.005,straw,rng.uniform(.80,.98),5)
    for j,(x,y) in enumerate(((xl,-.48),(xl,yb),(xr,.51),(.64,yb),(.20,yf))):
        b.rock((x+.048*sin(j*7),y+.095,.132),(.18,.137,.08),moss,.77)
    # Two turns of a rough rope hanging from a pen post; locked to a wooden peg.
    px,py=xr-.05,.51-.073
    b.stick((px,py+.11,.687),(px,py-.03,.685),.018,.017,dark,.88,6)
    for row in (0,1):
        for j in range(14):
            a=j*2*pi/14; c=(j+1)*2*pi/14
            A=(px-.064*cos(a),py-.018-row*.018,.583+.103*sin(a))
            C=(px-.064*cos(c),py-.018-row*.018,.583+.103*sin(c))
            b.stick(A,C,.011,.010,cloth,.72,5)


def hunter(b):
    """Squat cabin, short porch and a separate working hide frame."""
    w,d=2.22,2.52
    shell(b,w,d,1.63,.94,wall=wood,roofmat=straw,door=-.31,base=.30,over=.25,window=True,rear=False)
    # Set a ceremonial-but-practical front entrance around the same grounded
    # treads. The deep timber surround has recessed fields, not bright glyphs.
    dx=-.31; wy=-d/2
    for side in (-1,1):
        x=dx+side*.469
        b.prism((x,wy-.069,.875),(.163,.155,1.246),dark,.91,grain=2,taper=.045)
        for k in range(2):
            zz=.74+k*.25
            for f in (-1,1):
                A=(x+.037*f,wy-.147,zz)
                B=(x,wy-.149,zz-.040*f)
                b.stick(A,B,.0065,.0053,tar,.64,5)
    # Deep segmented lintel: five diamond-shaped valleys milled into the face.
    # Wide outer shoulders cover the ends of the spanning beam.
    zlo,zhi=1.43,1.595; ya,yf,yc=wy-.010,wy-.182,wy-.168
    b.prism((dx,ya-.018,(zlo+zhi)*.5),(1.103,.121,zhi-zlo),dark,.84,grain=0,taper=.04)
    x0=dx-.552; lane=1.104/11
    for j in range(11):
        lo=x0+j*lane; hi=lo+lane
        if j%2==0 or j in (0,10):
            b.q([(lo,yf,zlo),(hi,yf,zlo),(hi,yf,zhi),(lo,yf,zhi)],dark,.91,[(j*.12,.2),((j+1)*.12,.2),((j+1)*.12,.8),(j*.12,.8)])
        else:
            P=((lo+hi)*.5,yf,zlo+.032); R=(hi-.011,yf,(zlo+zhi)*.5)
            S=((lo+hi)*.5,yf,zhi-.031); L=(lo+.011,yf,(zlo+zhi)*.5)
            C=((lo+hi)*.5,yc,(zlo+zhi)*.5)
            u=j*.12; U=(j+1)*.12
            b.q([(lo,yf,zlo),(hi,yf,zlo),R,P],dark,.91)
            b.q([(hi,yf,zlo),(hi,yf,zhi),S,R],dark,.90)
            b.q([(hi,yf,zhi),(lo,yf,zhi),L,S],dark,.89)
            b.q([(lo,yf,zhi),(lo,yf,zlo),P,L],dark,.91)
            for X,Y,shade in ((P,R,.60),(R,S,.71),(S,L,.75),(L,P,.62)):
                b.add([X,Y,C],(0,1,2),tar,shade,[(u,.25),(U,.25),((u+U)/2,.73)])
    for zz in (zlo,zhi):
        b.q([(x0,ya,zz),(x0,yf,zz),(x0+1.104,yf,zz),(x0+1.104,ya,zz)],dark,.89,reverse=zz==zlo)
    for x in (x0,x0+1.104):
        b.q([(x,ya,zlo),(x,yf,zlo),(x,yf,zhi),(x,ya,zhi)],dark,.84,reverse=x==x0+1.104)
    # Short projecting timber brow, supported by two full knee braces.
    # It stops well before the existing lowest tread, leaving the route open.
    for s in (-1,1):
        x=dx+s*.466
        b.stick((x,wy-.099,1.330),(x,wy-.342,1.598),.043,.039,dark,.84,7)
    b.prism((dx,wy-.287,1.619),(1.18,.130,.085),dark,.90,grain=0)
    for i in range(7):
        x=dx+(i-3)*.165
        b.q([(x-.081,wy-.372,1.656),(x+.081,wy-.372,1.656),
             (x+.081,wy+.019,1.749),(x-.081,wy+.019,1.749)],tar,.95-.034*sin(i*1.7),
            [(0,0),(0,.28),(1,.28),(1,0)])
        b.q([(x-.081,wy-.372,1.656),(x-.081,wy-.368,1.616),
             (x+.081,wy-.368,1.616),(x+.081,wy-.372,1.656)],dark,.84)
    b.q([(dx-.576,wy+.014,1.703),(dx+.576,wy+.014,1.703),
         (dx+.576,wy-.369,1.616),(dx-.576,wy-.369,1.616)],dark,.74)
    # Two small wooden runners stored on a pegrail beside the entrance.
    # Curved tips and wide, muted bindings make them identity details, not torches.
    rc=.667
    b.prism((rc,wy-.085,.952),(.473,.149,.097),dark,.79,grain=0)
    for i in range(2):
        x=rc+(-.079 if i==0 else .077)
        span=1.17+(.046 if i else -.021)
        qs=[(x-.035,wy-.162,.313),(x,wy-.176,.704),
            (x+.035,wy-.183,1.122),(x+.046,wy-.198,.313+span-.08),
            (x+.039,wy-.238,.313+span)]
        for j,(a,c) in enumerate(zip(qs,qs[1:])):
            w=.037 if j<3 else .032
            L=(a[0]-w,a[1],a[2]);R=(a[0]+w,a[1],a[2])
            S=(c[0]+w,c[1],c[2]);T=(c[0]-w,c[1],c[2])
            ps=[L,R,S,T]
            b.q(ps,bark,.90+.04*i,[(0,0),(0,.23),(1,.23),(1,0)])
            bs=[(u,v+.029,z) for u,v,z in ps]
            b.q(bs,dark,.82,reverse=True)
            b.q([L,T,bs[3],bs[0]],dark,.74)
            b.q([R,bs[1],bs[2],S],dark,.82)
            if j==0: b.q([L,bs[0],bs[1],R],dark,.77)
            if j==3: b.q([T,S,bs[2],bs[3]],bark,.86)
        b.prism((x+.022,wy-.197,.951),(.098,.036,.064),cloth,.68,taper=.07)
    b.stick((rc-.201,wy-.079,.964),(rc-.201,wy-.228,.977),.018,.014,dark,.82,6)
    # Side woodshed tucks into the rear part of the right eave, giving the
    # cabin a distinct staggered silhouette without a second enclosed room.
    xa,xb=1.108,2.041; ya,yb=.53,1.46
    def lean_z(x):return 1.586-.48*(x-xa)
    for y in (ya+.050,yb-.049):
        _post(b,xb-.08,y,lean_z(xb-.08))
        b.stick((xb-.08,y,.79),(xb-.35,y,lean_z(xb-.35)-.029),.035,.031,dark,.79,6)
        b.stick((xa,y,lean_z(xa)-.029),(xb,y,lean_z(xb)-.029),.054,.046,dark,.86,7)
    b.prism((xb-.08,(ya+yb)/2,lean_z(xb-.08)-.046),(.091,yb-ya,.109),dark,.83,grain=1)
    b.prism((xa,(ya+yb)/2,lean_z(xa)-.058),(.136,yb-ya,.103),dark,.84,grain=1)
    ylo,yhi=ya-.075,yb+.073
    for row in range(4):
        u=xa-.07+row*(xb-xa+.21)/4
        v=xa-.07+(row+1)*(xb-xa+.21)/4
        for i in range(9):
            c=ylo+(yhi-ylo)*i/9;d=ylo+(yhi-ylo)*(i+1)/9
            vl=v+.016*sin(i*3.2) if row==3 else v
            vr=v+.016*sin((i+1)*3.2) if row==3 else v
            P=(u,c,lean_z(u)+.054);Q=(vl,c,lean_z(vl)+.031)
            S=(u,d,lean_z(u)+.054);T=(vr,d,lean_z(vr)+.031)
            b.q([P,Q,T,S],straw,.91+.05*sin(i*4+row),[(i*.18,row*.31),(i*.18,(row+1)*.31),((i+1)*.18,(row+1)*.31),((i+1)*.18,row*.31)])
            b.q([Q,(vl,c,lean_z(vl)-.028),(vr,d,lean_z(vr)-.028),T],straw,.77)
    b.q([(xa,yhi,lean_z(xa)-.025),(xb,yhi,lean_z(xb)-.025),
         (xb,ylo,lean_z(xb)-.025),(xa,ylo,lean_z(xa)-.025)],dark,.81)
    # Low original-looking rubble on the east sill, not a surrounding scatter carpet.
    for j in range(5):
        y=-.89+j*.37
        b.rock((1.25,y,.105),(.24,.28,.165),stone,.79+.10*sin(j*2))
        if j%3==1:
            b.rock((1.28,y+.034,.163),(.165,.18,.064),moss,.78)
    # Rack set visibly beyond the side wall. Two full-height posts and bracing.
    rx=1.72
    for y in (-1.00,.39):
        _post(b,rx,y,1.23)
    b.stick((rx,-1.05,1.17),(rx,.45,1.17),.055,.047,dark,.87,7)
    b.stick((rx,-1.05,.44),(rx,.45,.44),.044,.04,dark,.81,7)
    for y in (-.91,.34):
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
    for x in (1.48,1.782):
        b.prism((x,.998,.091),(.078,.642,.097),dark,.75,grain=1)
    for row,N in enumerate((3,2)):
        for j in range(N):
            y=.996+(j-(N-1)/2)*.218
            z=.184+.10*row
            b.stick((1.405,y,z),(1.829+.041*sin((j+row)*2.6),y+.019,z+.017),.052,.057,bark,.86+.05*sin(j),6)
