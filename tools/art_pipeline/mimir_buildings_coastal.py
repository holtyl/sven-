"""Coastal forms for the Sven building kit (front faces negative Y)."""
from math import sin, cos, pi
from mimir_building_kit import m, shell, roof, stone_base, wood, dark, stone, straw, iron, moss, cloth, tar, bark, line, deck
from mimir_farm_materials import make

def beam(b,a,c,r=.06,mat=dark,n=8):
    line(b,a,c,r,mat,n)

def plank(b,x,y,z,w,d,h=.075,mat=wood,shade=.90,grain=1):
    b.prism((x,y,z),(w,d,h),mat,shade,grain=grain)

def steps(b,x,y,width,levels=2):
    for i in range(levels):
        z=.09+(levels-i)*.103
        plank(b,x,y-i*.24,z,width,.28,.092,wood,.87+.04*i,0)
    for k in (-1,1):
        beam(b,(x+k*(width*.5-.10),y+.12,.08+.106*levels),(x+k*(width*.5-.10),y-.24*(levels-1)-.10,.117),.065,dark)

def bollard(b,x,y,height=.59):
    beam(b,(x,y,.025),(x,y,height),.08,dark,9)
    for z in (.42,.45):
        # Two carefully restrained dark bands, not unexplained hardware on the post.
        b.prism((x,y,z),(.156,.156,.025),tar,.85)

def coil(b,x,y,z,rad=.105,count=2,mat=cloth):
    # Flattened coil sitting on a real floor or worktop, with a loose tail.
    pts=[]
    for k in range(23*count+1):
        t=k/23*2*pi
        r=rad*(.55+.43*k/(23*count))
        pts.append((x+r*cos(t),y+r*sin(t),z+.009*k/(23*count)))
    for a,c in zip(pts,pts[1:]):
        beam(b,a,c,.012,mat,5)
    new=(x+1.45*rad,y+.31*rad,z+.008)
    beam(b,pts[-1],new,.011,mat,5)

def wooden_crate(b,x,y,z,w=.37,d=.29):
    # Short side grain break (cleats) makes the crate read from player distance.
    plank(b,x,y,z+.030,w,d,.060,wood,.83,0)
    for side in (-1,1):
        for q in range(3):
            off=z+.087+.051*q
            plank(b,x,y+side*(d-.038)/2,off,w,.038,.049,wood,.77+.065*q,0)
            plank(b,x+side*(w-.033)/2,y,off,.033,d-.074,.049,dark,.88,1)
    for xx in (-.34,.34):
        plank(b,x+xx*w,y-d*.5-.011,z+.117,.043,.027,.209,dark,.89,2)

def verge_mark(b,x,y,z,scale=1.0,contrast=.71):
    # Same grain/face as the timbers, with tiny bevel-like tonal strokes.
    plank(b,x,y,z,.68*scale,.076,.178*scale,dark,.94,0)
    for cx in (-.18,0,.18):
        dx=.07*scale
        xx=x+cx*scale
        coords=[(xx-dx,y-.039,z),(xx,y-.039,z+.052*scale),(xx+dx,y-.039,z),(xx,y-.039,z-.052*scale)]
        for a,c in zip(coords,coords[1:]+coords[:1]):
            b.stick(a,c,.007*scale,.0067*scale,tar,contrast,4)

def fish_string(b,wall_y):
    # Pegs are mortised into the front wall and end in visible tied rope loops.
    y=wall_y-.236
    xa,xb=.19,1.085
    for x in (xa,xb):
        beam(b,(x,wall_y+.042,1.387),(x,y-.036,1.394),.039,dark,7)
        for u in (-.015,.015):
            beam(b,(x+u,y-.012,1.366),(x+u,y-.008,1.419),.012,cloth,5)
    def zz(t):
        return 1.392-.058*sin(pi*t)
    for i in range(12):
        a,c=i/12,(i+1)/12
        beam(b,(xa+(xb-xa)*a,y,zz(a)),(xa+(xb-xa)*c,y,zz(c)),.013,cloth,5)
    mi=next((i for i,mat in enumerate(m.mats) if mat.name=='Fish | salt-cured warm silver'),None)
    if mi is None:
        mi=len(m.mats)
        m.mats.append(make('Fish | salt-cured warm silver','soapstone',(.427,.359,.262),411,.93))
    for t,L,lean,turn,tone,drop in (
        (.19,.306,-.09,-.17,.87,.094),
        (.50,.378,.08,.24,1.0,.079),
        (.81,.326,-.07,-.31,.95,.107),
    ):
        X,Z=xa+(xb-xa)*t,zz(t)-drop
        cy,sy=cos(turn),sin(turn)
        def P(u,v,z):
            return (X+u*cy-v*sy+lean*z*L,y+u*sy+v*cy,Z-z*L)
        # Tail loop wraps the scaled peduncle; two angled cord legs reach the main rope.
        for u in (-.012,.012):
            beam(b,(X+u*.24,y,zz(t)+.009),P(u,-.006,.037),.008,cloth,5)
        # Thickened, angular dried fillet: compressed profile, forked caudal fin,
        # dorsal triangle, side fin and a tapered head with little inset eye marks.
        stations=[(0,.029,.039),(.14,.077,.079),(.36,.154,.084),(.59,.181,.084),(.77,.139,.064),(.91,.073,.047),(1.0,.023,.021)]
        rings=[]
        for z,w,d in stations:
            rings.append([P(w*L*cos(k*pi/3),d*L*sin(k*pi/3),z) for k in range(6)])
        for j in range(len(rings)-1):
            for k in range(6):
                u=(k+1)%6
                b.q([rings[j][k],rings[j][u],rings[j+1][u],rings[j+1][k]],mi,tone*(.78 if k in (0,5) else .99),
                    [(k/6,j/6),((k+1)/6,j/6),((k+1)/6,(j+1)/6),(k/6,(j+1)/6)],True)
        b.add(rings[0],tuple(range(6)),mi,tone*.79,[(.5+.42*cos(k*pi/3),.5+.42*sin(k*pi/3)) for k in range(6)])
        b.add(rings[-1],tuple(reversed(range(6))),mi,tone*.90,[(.5+.42*cos(k*pi/3),.5+.42*sin(k*pi/3)) for k in range(6)])
        def fin(points,shade):
            front=[P(u*L,-.013*L,z) for u,z in points]
            back=[P(u*L,.010*L,z) for u,z in points]
            for side,verts in ((1,front),(-1,back)):
                b.add(verts,(0,1,2) if side>0 else (2,1,0),mi,shade)
        fin([(0,.05),(-.16,-.197),(0,-.120)],tone*.81)
        fin([(0,.05),(0,-.120),(.16,-.197)],tone*.78)
        fin([(.137,.31),(.254,.43),(.171,.59)],tone*.73)
        fin([(-.139,.43),(-.221,.55),(-.164,.64)],tone*.83)
        fin([(-.03,.58),(-.149,.74),(-.011,.72)],tone*.85)
        # Small eye and gill accents on the visible face, not shiny painted dots.
        for side in (-1,1):
            e=P(-.045*L,side*.045*L,.82)
            b.rock(e,(.018,.012,.018),tar,.79)
            g0=P(.028*L,side*.084*L,.675)
            g1=P(.051*L,side*.067*L,.770)
            beam(b,g0,g1,.0041,tar,4)

def fisherman(b):
    w,d=2.37,3.21
    shell(b,w,d,1.81,1.04,wall=wood,roofmat=straw,door=-.39,window=True,base=.305,over=.285,steps=False)
    y0=-d/2-.48
    deck(b,-.015,y0,2.42,1.00,.334,wood)
    for x in (-.887,.857):
        for y in (y0-.37,y0+.29):
            b.rock((x,y,.062),(.25,.23,.142),stone,.79)
            beam(b,(x,y,.092),(x,y,.251),.066,dark,8)
    steps(b,-.40,y0-.59,1.07,2)
    verge_mark(b,-.39,-d/2-.088,1.694)
    fish_string(b,-d/2)
    wooden_crate(b,.67,y0-.092,.335)
    coil(b,.969,y0+.236,.345,.127)
    # A freestanding airing rack standing on two low sockets, neither attached to the
    # wall nor held by odd projecting feet. The net sags between visible rail lashings.
    x0,x1=1.69,2.76
    y=-.98
    for x in (x0,x1):
        b.rock((x,y,.069),(.25,.24,.166),stone,.84)
        beam(b,(x,y,.09),(x,y,1.47),.058,dark,9)
    beam(b,(x0-.07,y,1.409),(x1+.07,y,1.409),.055,dark,8)
    def netpt(i,j):
        return (x0+.072+(x1-x0-.144)*i/8,
                y-.034-.083*sin(pi*i/8)*sin(pi*j/7),
                1.357-.79*j/7-.066*sin(pi*i/8))
    for i in range(9):
        for j in range(7):
            beam(b,netpt(i,j),netpt(i,j+1),.0075,cloth,4)
    for j in range(8):
        for i in range(8):
            beam(b,netpt(i,j),netpt(i+1,j),.0075,cloth,4)
    for i in (0,2,4,6,8):
        xp,yp,zp=netpt(i,0)
        beam(b,(xp,y-.031,1.451),(xp,yp,zp),.013,cloth,5)
        beam(b,(xp+.012,y+.029,1.447),(xp+.012,yp,zp),.009,cloth,5)
    for i in (1,3,5,7):
        xp,yp,zp=netpt(i,7)
        b.rock((xp,yp,zp-.012),(.045,.056,.048),stone,.89)
    # Worn patch on rear siding and sheltered moss where damp stone meets timber.
    for j in range(4):
        b.rock((1.452,.26+j*.19,.126-.012*j),(.118,.22,.095),moss,.72+.054*j)
    for j in range(2):
        plank(b,1.27,.95+.038*j,.45+.075*j,.027,.43,.069,bark,.72,1)
        for dy in (-.158,.169):
            plank(b,1.289,.95+.038*j+dy,.45+.075*j,.017,.021,.025,iron,.73)

def seahouse(b):
    w,d=3.00,2.48
    # Same board geometry; a local washed honey-oak color leaves joinery and
    # roof slate untouched. Do not recolor any other building.
    warm=next((i for i,mat in enumerate(m.mats) if mat.name=='Oak | salt-weathered honey boards'),None)
    if warm is None:
        warm=len(m.mats)
        m.mats.append(m.textured('Oak | salt-weathered honey boards','wood',(.322,.225,.154)))
    shell(b,w,d,1.64,.79,wall=warm,roofmat=straw,door=.40,window=True,base=.330,over=.20,steps=False,front_window=(-.90,.49))
    # Low house sits on a continuous two-course plinth, with no exterior pile against its wall.
    y0=-d/2-.239
    deck(b,.41,y0,1.22,.52,.354,wood)
    for x in (-.023,.843):
        b.rock((x,y0-.11,.061),(.25,.23,.145),stone,.83)
        beam(b,(x,y0-.11,.090),(x,y0-.11,.286),.071,dark,8)
    steps(b,.41,-d/2-.567,1.10,2)
    # Front window built by shell. These hinges and shutter leaves are beside,
    # not in front of, the actual opening. Direction splays outward in plan.
    z=.330+(1.64-.330)*.625
    for sign in (-1,1):
        hx=-.90+sign*.310
        yaw=sign*-.43
        b.prism((hx+sign*.104,-d/2-.114,z),(.236,.045,.448),wood,.75,yaw=yaw,grain=2)
        for zz in (z-.154,z+.154):
            b.prism((hx+sign*.105,-d/2-.143,zz),(.203,.023,.039),dark,.86,yaw=yaw,grain=0)
            plank(b,hx,-d/2-.131,zz,.050,.020,.037,iron,.70,0)
    verge_mark(b,.40,-d/2-.075,1.822,.82)
    # A small lee storage canopy, securely fixed to the side ledger and round outer supports.
    x0,x1=1.512,2.165
    ya,yb=.272,1.27
    zs,ze=1.699,1.333
    for y in (ya+.09,yb-.09):
        b.rock((2.084,y,.068),(.24,.24,.162),stone,.79)
        beam(b,(2.084,y,.108),(2.084,y,1.367),.078,dark,9)
        beam(b,(2.084,y,1.04),(2.014,y+(.269 if y<.5 else -.269),1.316),.046,dark,7)
        beam(b,(1.498,y,1.631),(2.192,y,1.291),.052,dark,8)
    beam(b,(2.085,ya-.02,1.343),(2.085,yb+.02,1.343),.056,dark,8)
    for j in range(7):
        a=ya+(yb-ya)*j/7
        c=ya+(yb-ya)*(j+1)/7-.005
        b.q([(x0,a,zs),(x1,a,ze),(x1,c,ze-.007),(x0,c,zs)],tar,.79+.054*sin(j*3.1),[(0,0),(1,0),(1,1),(0,1)])
        b.q([(x1,a,ze),(x1,a,ze-.046),(x1,c,ze-.052),(x1,c,ze-.007)],dark,.78)
    wooden_crate(b,1.983,.789,.078,.34,.32)
    coil(b,1.954,.533,.084,.091)
    for j in range(5):
        b.rock((1.747,-.76+j*.17,.123),(.105,.183,.094),moss,.66+.046*j)

def shipyard(b):
    # Open-sided boathouse: the front stays clear and the bones of the boat read first.
    w,d=3.48,3.35
    for x in (-1.44,1.44):
        for y in (-.87,1.19):
            b.rock((x,y,.091),(.44,.43,.26),stone,.86)
            beam(b,(x,y,.165),(x,y,2.13),.115,dark,9)
            toward=.49 if y<0 else -.49
            beam(b,(x,y,1.38),(x,y+toward,2.04),.070,dark,8)
        beam(b,(x,-1.14,2.06),(x,1.48,2.06),.098,dark,9)
    for y in (-.87,1.19):
        beam(b,(-1.60,y,2.075),(1.60,y,2.075),.09,dark,8)
        for sign in (-1,1):
            beam(b,(sign*1.82,y,2.090),(0,y,2.761),.058,dark,8)
            beam(b,(sign*1.44,y,2.077),(sign*1.44,y,2.231),.067,dark,8)
        beam(b,(0,y,2.095),(0,y,2.756),.052,dark,8)
    # Rear plank baffle only; sides remain open to the slip.
    for i in range(16):
        x=(i-7.5)*.176
        plank(b,x,1.205,1.004,.168,.098,1.81,wood,.76+.08*sin(i*3.2),2)
    roof(b,w,2.87,2.055,.76,mat=straw,over=.24)
    # Parallel runners slope gently down to the shoreline. Sleepers break up the long footprint.
    for x in (-.50,.50):
        beam(b,(x,-3.03,.13),(x,1.02,.29),.077,dark)
    for i in range(11):
        y=-2.86+i*.35
        z=.076+(y+2.86)*.039
        plank(b,0,y,z,1.37,.135,.11,wood,.84+.08*sin(i*2.3),0)
        for x in (-.50,.50):
            plank(b,x,y,z+.071,.048,.047,.024,iron,.87,1)
    # Curved keel and unfinished ribs. Hull spars are fitted to the runners by cradle blocks.
    for y in (-1.68,-.69,.29):
        plank(b,0,y,.299,1.25,.10,.17,dark,.78,0)
        for x in (-.24,.24):
            beam(b,(x,y,.34),(.02 if x>0 else -.02,y,.47),.043,wood)
    keel=[(0,-2.32,.58),(0,-1.89,.44),(0,-.92,.428),(0,.36,.463),(0,.91,.575)]
    for a,c in zip(keel,keel[1:]):
        beam(b,a,c,.058,dark)
    for i,y in enumerate((-1.80,-1.30,-.80,-.29,.23,.66)):
        radius=(.42,.64,.72,.70,.59,.37)[i]
        for s in (-1,1):
            steps=[(0,y,.445),(s*radius*.34,y,.475),(s*radius*.69,y,.56),(s*radius*.915,y,.715),(s*radius,y,.88+.06*sin(i))]
            for a,c in zip(steps,steps[1:]):
                beam(b,a,c,.044,wood)
    # Spare planks, clipped to the work floor outside the runners.
    for y in (-.25,.91):
        plank(b,1.04,y,.086,.46,.12,.125,dark,.81,0)
    deck(b,1.04,.32,.47,1.49,.147,wood)
    for k in range(3):
        plank(b,1.04+.027*k,.43-.04*k,.190+.047*k,.237,1.27-.14*k,.047,wood,.87,1)

    # Fitted pins at braces, stock tie downs, and a shallow damp edge beneath the landings.
    for x in (-1.44,1.44):
        for y in (-.878,1.19):
            for side in (-1,1):
                plank(b,x+side*.099,y,1.375,.023,.061,.061,bark,.74,0)
            plank(b,x,y-.096,2.054,.047,.020,.054,iron,.74,0)
            for j in range(2):
                b.rock((x+(.138 if x>0 else -.138),y+.081*j,.132),(.141,.13,.070),moss,.83)
    coil(b,1.090,-.053,.317,.076)
    # Short rack for pins and wedge stock, housed along the outer rail to leave the slip clear.
    for y in (-.32,.105):
        plank(b,-1.00,y,.157,.141,.136,.193,dark,.82,0)
    plank(b,-1.00,-.114,.252,.285,.571,.062,wood,.84,1)
    for j in range(3):
        plank(b,-1.06+j*.049,-.121+j*.037,.303,.036,.247,.039,wood,.76+.07*j,1)
