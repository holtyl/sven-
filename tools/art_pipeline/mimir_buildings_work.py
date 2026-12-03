"""Three independent Nordic farm workshop assemblies; metres, front along -Y."""
from math import sin, cos
import mimir_level1 as _m
from mimir_farm_materials import make as _material
from mimir_building_kit import (
    shell, roof, stone_base, wood, dark, stone, straw, iron, moss,
    cloth, tar, bark, line, deck,
)

rind=len(_m.mats)
_m.mats.append(_material("Natural cheese rind | warm ivory", "soapstone", (.53,.435,.272), 881, .96))

def P(b,x,y,z,dx,dy,dz,mat,shade=.90,**opts):
    b.prism((x,y,z),(dx,dy,dz),mat,shade,**opts)

def pole(b,a,c,r=.065,mat=dark):
    b.stick(a,c,r,r*.92,mat,.88,8)

def slab(b,points,material,shade=.87):
    b.q(points,material,shade,[(0,0),(1,0),(1,1),(0,1)])

def pier(b,x,y,width=.28,height=.31):
    b.rock((x,y,height*.49),(width,width*.97,height*1.2),stone,.77)
    P(b,x,y,height*.62,width*.58,width*.62,height*.76,stone,.83)

def chimney(b,x,y,low,high,wide,deep,shade=.79):
    """Fitted four-wall stone stack with a recessed mouth, not a solid prism."""
    pitch=.135
    levels=max(3, int((high-low)/pitch+.5))
    dz=(high-low)/levels
    for j in range(levels):
        z=low+(j+.5)*dz
        u=.006*sin(7*j)
        for k in (-1,1):
            P(b,x+k*(wide/2-.056),y+u,z,.113,deep+.012,dz-.001,
              stone,shade+.045*sin(j*1.8+k),yaw=.008*sin(j+k),taper=.019)
            P(b,x+u*.6,y+k*(deep/2-.054),z+.003,wide-.211,.108,dz-.002,
              stone,shade+.057*cos(j*2.3+k),yaw=.009*cos(j-k),taper=.012)
    z=high+.023
    for k in (-1,1):
        P(b,x+k*(wide/2-.030),y,z,.129,deep+.079,.083,stone,shade*1.12)
        P(b,x,y+k*(deep/2-.026),z,wide-.189,.119,.083,stone,shade*1.10)
    # Low dark lining of the mouth only; it never covers the opening.
    for k in (-1,1):
        P(b,x+k*(wide/2-.105),y,high-.173,.025,deep-.209,.328,stone,.54)
        P(b,x,y+k*(deep/2-.101),high-.173,wide-.217,.025,.328,stone,.55)

def lean(b,x0,x1,y0,y1,high,low,n=15):
    """A pitched lean-to running along +X, planked eaves and real supporting beams."""
    dy=(y1-y0)/n
    for j in range(n):
        a=y0+j*dy
        c=a+dy
        nudge=.011*sin(j*4.3)
        slab(b,[(x0,a,high+.016),(x1,a,low+nudge+.016),
                (x1,c,low+nudge+.016),(x0,c,high+.016)],straw,.82+.07*sin(j*3.6))
        slab(b,[(x1,a,low-.045),(x1,c,low-.045),(x1,c,low+nudge+.016),
                (x1,a,low+nudge+.016)],wood,.81)
    # Roof underside and both framed gable edges.
    slab(b,[(x1,y0,low-.039),(x0,y0,high-.039),(x0,y1,high-.039),
            (x1,y1,low-.039)],dark,.84)
    for y in (y0+.03,y1-.03):
        pole(b,(x0,y,high-.055),(x1+.025,y,low-.053),.062,dark)
    P(b,x1-.23,(y0+y1)/2,low-.114,.144,y1-y0+.04,.135,dark,.89,grain=1)
    a=x1-.25
    P(b,x0+.20,(y0+y1)/2,high-.13,.124,y1-y0-.15,.134,dark,.87,grain=1)
    for y,j in ((y0+.21,1),(y1-.18,-1)):
        pier(b,a,y,.24,.23)
        pole(b,(a,y,.19),(a,y,low-.102),.074,dark)
        pole(b,(a,y,low-.52),(a,y+j*.35,low-.139),.042,dark)

def dairy(b):
    """A closed warm room and a visibly ventilated whey-draining porch."""
    shell(b,2.68,3.76,1.85,.86,door=.22,base=.28,over=.25)
    chimney(b,.66,.63,2.02,3.12,.44,.42,.92)
    # Stone approach and wooden half-porch, leaving the doorway clear.
    for j in range(2):
        z=.105+.077*j
        P(b,.22,-2.232+j*.12,z,.93,.29,.065,wood,.90-.07*j,grain=0)
    for x in (-.16,.60):
        pole(b,(x,-2.37,.075),(x,-1.99,.217),.042,dark)
    # Side-draining shelter: a small low roof, airy shutters and drying rounds.
    lean(b,1.25,2.54,-1.25,1.27,1.98,1.58,14)
    deck(b,1.90,.08,1.08,2.27,.191,wood)
    for y in (-.95,.92):
        pier(b,1.93,y,.23,.18)
    for x in (1.55,2.17):
        for y in (-.54,.82):
            P(b,x,y,.57,.09,.09,.75,dark,.84,grain=2)
    for z in (.49,.89):
        for j in range(5):
            P(b,1.87+(j-2)*.137,.14,z,.122,1.51,.066,wood,.87+.03*sin(j*2),grain=1)
        for y in (-.53,.83):
            P(b,1.86,y,z-.052,.72,.12,.08,dark,.83,grain=0)
    # Closed, squat cheese wheels (subdued natural rind; no decorative signs).
    for j,(x,y,z) in enumerate(((1.78,-.31,.555),(1.91,.28,.555),
                               (1.81,.62,.953),(1.93,-.03,.953))):
        b.stick((x,y,z-.036),(x,y,z+.069),.155,.163,rind,.95+.015*j,12)
    for j in range(7):
        P(b,1.45,1.03-j*.282,1.223,.078,.105,.435,dark,.88+.02*sin(j),grain=2)
    P(b,1.45,.18,1.00,.11,1.97,.082,dark,.88,grain=1)
    P(b,1.45,.18,1.445,.11,1.97,.082,dark,.91,grain=1)

def smithy(b):
    """Stone hearth and dark, open work bay, built for ordinary village tools."""
    # Rear service room with blackened plank wall; the front work area is open.
    shell(b,2.74,2.62,1.88,.88,wall=dark,roofmat=straw,door=0.0,
          window=False,base=.27,over=.24)
    chimney(b,.76,-1.79,1.83,2.94,.62,.61,.62)
    # Full-width covered bay as forward projection of the back wall shed.
    for x in (-1.26,1.26):
        pier(b,x,-2.88,.36,.27)
        pole(b,(x,-2.88,.23),(x,-2.88,1.735),.096,dark)
        pole(b,(x,-2.88,1.28),(x*.71,-2.88,1.705),.056,dark)
    # Gable width visible under the narrow roof extension.
    P(b,0,-2.88,1.716,2.74,.151,.143,dark,.86,grain=0)
    for k in (-1,1):
        P(b,k*1.30,-2.03,1.739,.159,1.74,.143,dark,.88,grain=1)
        for j in range(9):
            y=-3.14+j*.204
            yy=y+.204
            slab(b,[(0,y,2.48),(k*1.59,y,1.806),(k*1.59,yy,1.806),
                    (0,yy,2.48)],straw,.74+.06*sin(j*3+k))
        pole(b,(0,-3.13,2.455),(k*1.58,-3.13,1.776),.058,dark)
        pole(b,(0,-1.32,2.455),(k*1.58,-1.32,1.776),.053,dark)
    pole(b,(0,-3.16,2.49),(0,-1.27,2.49),.047,straw)
    # Individual flat hearth pavers instead of raised, floating platform.
    for i in range(6):
        for j in range(3):
            x=(i-2.5)*.452+.024*sin(j+i*7)
            y=-2.88+j*.528+.018*cos(i*5+j)
            b.rock((x,y,.106),(.53,.65,.146),stone,.59+.12*sin(i*3+j))
    # Open firebox below the stack, with real dark cavity around its coal bed.
    P(b,.75,-1.66,.29,.84,.56,.29,stone,.70)
    P(b,.75,-1.58,.616,.79,.39,.095,stone,.62)
    for x in (.42,1.08):
        P(b,x,-1.69,.48,.22,.47,.32,stone,.66)
    P(b,.75,-1.475,.484,.55,.078,.246,stone,.54)
    # Sloped stone hood leads directly from the firebox into the above-roof stack.
    for x in (.475,1.025):
        P(b,x,-1.70,.954,.17,.44,.73,stone,.61)
    for j in range(5):
        P(b,.76,-1.73,1.317+j*.111,.60-.022*j,.46-.019*j,.112,
          stone,.61+.037*sin(j*1.6),taper=.022)
    P(b,.76,-1.76,1.865,.46,.374,.314,stone,.60)
    for j in range(6):
        b.rock((.57+j*.073,-1.789+.04*cos(j*2),.449),(.11,.133,.073),iron,.63)
    # Low traditional smith's anvil profile, tied onto a flat wooden block.
    x,y=-.15,-2.33
    b.stick((x,y,.16),(x,y,.56),.227,.202,bark,.88,10)
    P(b,x,y,.574,.43,.241,.079,iron,.88)
    P(b,x,y,.670,.256,.191,.143,iron,.83,taper=-.23)
    P(b,x+.016,y,.762,.465,.194,.08,iron,.90)
    # A drawn-out horn and a modest narrower tail, facing along the front beam.
    ps=[(x-.211,y-.093,.721),(x-.211,y+.091,.721),(x-.365,y,.749)]
    b.add(ps,(0,1,2),iron,.83,[(0,0),(0,1),(1,.5)])
    b.add([(x-.211,y+.090,.801),(x-.211,y-.093,.801),(x-.365,y,.749)],
          (0,1,2),iron,.91,[(0,1),(0,0),(1,.5)])
    b.add([ps[0],(x-.211,y-.093,.801),ps[2]],(0,1,2),iron,.87,[(0,0),(0,1),(1,.5)])
    b.add([ps[1],ps[2],(x-.211,y+.091,.801)],(0,1,2),iron,.85,[(0,0),(1,.5),(0,1)])
    P(b,-.98,-2.31,.342,.16,.14,.41,wood,.8,grain=2)
    P(b,-.98,-2.31,.567,.39,.29,.07,dark,.86)

def carpenter(b):
    """Wood joinery room with deep lean-to and hand-cut plank stock."""
    shell(b,2.78,3.12,1.94,1.04,door=-.44,base=.26,over=.22)
    lean(b,1.30,3.03,-1.79,1.44,2.035,1.635,20)
    deck(b,2.185,-.14,1.515,2.9,.20,wood)
    for y in (-1.44,1.13):
        for x in (1.64,2.48):
            pier(b,x,y,.29,.16)
    # Joinery bench, vise block and shaped board held along the broad face.
    for x in (1.85,2.62):
        for y in (-1.18,-.43):
            P(b,x,y,.435,.114,.114,.475,dark,.88,grain=2)
        P(b,x,-.805,.391,.09,.85,.108,dark,.85,grain=1)
    for j in range(3):
        P(b,2.24,-1.10+j*.298,.702,1.035,.284,.095,
          wood,.91+.025*cos(j),grain=0,taper=.014)
    P(b,2.234,-1.28,.723,.335,.163,.158,dark,.88,grain=0)
    pole(b,(2.228,-1.34,.733),(2.228,-1.57,.733),.029,iron)
    pole(b,(2.07,-1.535,.738),(2.385,-1.535,.735),.021,wood)
    P(b,2.29,-.748,.776,.822,.158,.047,bark,.94,grain=0,yaw=.11)
    # Stable stacked plank stock; every layer bears directly on the one below.
    for x in (1.78,2.38):
        P(b,x,.681,.258,.16,1.22,.07,dark,.78,grain=1)
    for row in range(4):
        for j in range(3 if row<3 else 2):
            x=1.83+j*.245+.027*cos(row+j)
            P(b,x,.67+.067*sin(row*3+j),.32+row*.057,.224,
              1.27+.12*sin(row*3+j),.058,wood,.81+.04*cos(j*3+row),
              grain=1,yaw=.029*sin(row+j))
    # Open, outside log skids with short split birch stock; grass datum is .075 m.
    for y in (-.163,1.108):
        P(b,3.16,y,.134,.77,.134,.125,dark,.79,grain=0)
    for j in range(3):
        xx=2.91+j*.222
        b.stick((xx,-.357,.294),(xx,1.263+.086*sin(j*2),.307),
                .098,.103,bark,.89+.032*j,9)
    for j in range(2):
        xx=3.022+j*.222
        b.stick((xx,-.281,.46),(xx,1.208+.122*sin(j*2),.474),
                .096,.099,wood,.95-.07*j,9)
    # A wall tool rail and three pinned peg forms, silhouette readable through bay.
    P(b,1.467,.376,1.293,.123,1.53,.13,dark,.92,grain=1)
    for j in range(6):
        y=-.229+j*.233
        pole(b,(1.463,y,1.295),(1.663,y,1.335),.022,wood)
    for j in range(3):
        x=-.48+j*.08
        P(b,x,-1.77,.127+j*.038,.86,.282,.059,wood,.85+j*.025,grain=0)
