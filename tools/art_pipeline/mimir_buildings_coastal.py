"""Coastal forms for the Sven building kit (front faces negative Y)."""
from math import sin, cos, pi
from mimir_building_kit import shell, roof, stone_base, wood, dark, stone, straw, iron, moss, cloth, tar, bark, line, deck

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

def fisherman(b):
    w,d=2.37,3.21
    shell(b,w,d,1.81,1.04,wall=wood,roofmat=straw,door=-.39,window=True,base=.305,over=.285,steps=False)
    # Utility stoop gives a clear route to the door; deck framing visibly bears on short piers.
    y0=-d/2-.48
    deck(b,-.015,y0,2.42,1.00,.334,wood)
    for x in (-1.08,1.08):
        for y in (y0-.41,y0+.35):
            b.rock((x,y,.043),(.25,.23,.17),stone,.79)
            beam(b,(x,y,.065),(x,y,.275),.081,dark,8)
    steps(b,-.40,y0-.59,1.07,2)
    # Narrow work rack against the visible long wall. Net geometry survives mobile mips.
    x0,x1=1.28,2.36
    y=-.90
    for x in (x0,x1):
        b.rock((x,y,.059),(.19,.19,.16),stone,.83)
        beam(b,(x,y,.09),(x,y,1.43),.054,dark)
        beam(b,(x,y,.12),(x,y+.43,.12),.049,wood)
    beam(b,(x0-.08,y,1.42),(x1+.08,y,1.42),.056,dark)
    def netpt(i,j):
        return (x0+.09+(x1-x0-.18)*i/8,
                y-.048-.075*sin(pi*i/8)*sin(pi*j/7),
                1.389-.84*j/7-.10*sin(pi*i/8))
    for i in range(9):
        for j in range(7):
            beam(b,netpt(i,j),netpt(i,j+1),.0075,cloth,4)
    for j in range(8):
        for i in range(8):
            beam(b,netpt(i,j),netpt(i+1,j),.0075,cloth,4)
    for i in (1,3,5,7):
        x0f,y0f,z0f=netpt(i,0)
        b.rock((x0f,y0f,z0f-.035),(.055,.067,.070),wood,1.04)
    # Spare poles and low bench, off the path and seated on the same grade.
    for i in range(3):
        beam(b,(1.25+.095*i,.48,.139),(1.25+.095*i,1.31,.184),.045,bark)
    for y in (.45,1.26):
        plank(b,1.35,y,.125,.43,.098,.18,wood,.81,0)

def seahouse(b):
    w,d=3.00,2.48
    shell(b,w,d,1.64,.79,wall=dark,roofmat=straw,door=.40,window=True,base=.330,over=.20,steps=False)
    # Squat, tapered stone windbreaks on the water-facing flank, not detached paving stones.
    for lane,shadow in ((-1.0,.86),(-.56,.94),(-.11,.88),(.34,.81),(.77,.89)):
        for z,scale in ((.132,1.0),(.336,.86),(.520,.71)):
            b.rock((1.48+.16*scale,lane,z),(.48*scale,.47,.245),stone,shadow)
    deck(b,.41,-d/2-.22,1.22,.52,.354,wood)
    for x in (.00,.82):
        b.rock((x,-d/2-.35,.13),(.25,.30,.20),stone,.88)
        beam(b,(x,-d/2-.35,.17),(x,-d/2-.35,.284),.069,dark)
    steps(b,.41,-d/2-.56,1.10,2)
    # Closed wind shutters on the front-facing wall; one palette of grey wood and subdued forged straps.
    for j in range(4):
        plank(b,-.90+(j-1.5)*.115,-d/2-.075,.979,.111,.072,.425,wood,.66+.031*j,2)
    for z in (.774,1.174):
        plank(b,-.90,-d/2-.105,z,.514,.036,.045,dark,.82,0)
    for x in (-1.18,-.62):
        plank(b,x,-d/2-.070,.979,.080,.071,.51,dark,.98,2)
        for z in (.82,1.12):
            plank(b,x,-d/2-.113,z,.058,.017,.026,iron,.87,0)
    # Projecting timber corner braces actually meet the wall plate below the low eaves.
    for y in (-d/2+.12,d/2-.13):
        beam(b,(1.53,y,.35),(1.53,y,1.65),.069,dark)
        beam(b,(1.53,y,1.24),(1.53,y+(.33 if y<0 else -.33),1.58),.042,dark)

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
