"""Three independent Nordic farm workshop assemblies; metres, front along -Y."""
from math import sin, cos, pi
import mimir_level1 as _m
from mimir_farm_materials import make as _material
from mimir_building_kit import (
    shell, wood, dark, stone, straw, iron, moss,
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

def roofskin(b,x0,x1,y0,y1,high,low,n=16,weather=.91):
    """Continuous worn rye plane, detail from shading and maps, not plywood strips."""
    reverse=x1<x0
    def pos(u,v,bottom=False):
        torn=(u**8)*(.007*sin(v*80)+.004*cos(v*174)+.005*sin(v*26))
        wobble=.071+.014*sin(pi*u)*sin(pi*v)+.009*sin(9*v+2*u)*sin(pi*u*.8)
        return (x0+(x1-x0)*(u+torn),y0+(y1-y0)*v,high+(low-high)*u+wobble-(.107 if bottom else 0))
    layers=8
    for j in range(layers):
        a,c=j/layers,(j+1)/layers
        for i in range(n):
            u,v=i/n,(i+1)/n
            q=weather+.025*sin(i*1.93+j)+.018*cos(i*2.72+j*.4)
            b.q([pos(a,u),pos(c,u),pos(c,v),pos(a,v)],straw,q,
                [(u*1.76,a*1.13),(u*1.76,c*1.13),(v*1.76,c*1.13),(v*1.76,a*1.13)],reverse)
            if j==layers-1:
                b.q([pos(1,u),pos(1,u,True),pos(1,v,True),pos(1,v)],straw,q*.94,
                    [(u*1.76,.60),(u*1.76,.79),(v*1.76,.79),(v*1.76,.60)],reverse)
        for v in (0,1):
            b.q([pos(a,v),pos(c,v),pos(c,v,True),pos(a,v,True)],straw,weather*.91,
                [(a,.37),(c,.37),(c,.52),(a,.52)],(not reverse)==(v==1))
    b.q([pos(1,0,True),pos(0,0,True),pos(0,1,True),pos(1,1,True)],dark,.81,None,reverse)

def lean(b,x0,x1,y0,y1,high,low,n=16,weather=.92):
    """Annex tucked beneath the longhouse eave."""
    roofskin(b,x0,x1,y0,y1,high,low,n,weather)
    # The straight dark elements are supporting fascia and tie-beams only.
    for y in (y0+.029,y1-.029):
        pole(b,(x0,y,high-.050),(x1+.014,y,low-.042),.066,dark)
    span=y1-y0
    P(b,x1-.208,(y0+y1)/2,low-.094,.171,span,.155,dark,.94,grain=1)
    P(b,x0+.108,(y0+y1)/2,high-.11,.153,span-.025,.153,dark,.88,grain=1)
    a=x1-.223
    for y,j in ((y0+.24,1),(y1-.21,-1)):
        pier(b,a,y,.28,.239)
        pole(b,(a,y,.208),(a,y,low-.118),.082,dark)
        pole(b,(a,y,low-.53),(a,y+j*.37,low-.106),.049,dark)

def moss_at(b,spots):
    for i,(x,y,angle) in enumerate(spots):
        for j in range(3):
            xx=x+(j-1)*.079*cos(angle)
            yy=y+(j-1)*.079*sin(angle)
            b.rock((xx,yy,.094+j*.013),(.14+.016*j,.081,.055),moss,.75+.07*sin(i+j))

def ring_at(b,x,y,z,r=.060,mi=iron,axis='y'):
    for j in range(10):
        a=j*2*pi/10;c=(j+1)*2*pi/10
        if axis=='x':p=(x,y+r*cos(a),z+r*sin(a));q=(x,y+r*cos(c),z+r*sin(c))
        else:p=(x+r*cos(a),y,z+r*sin(a));q=(x+r*cos(c),y,z+r*sin(c))
        pole(b,p,q,r*.15,mi)

def herb_braid(b,x,y,z):
    # Hook and ties actually meet the bunches instead of floating above the doorway.
    pole(b,(x,y+.042,z-.03),(x,y-.018,z),.021,dark)
    for j in range(4):
        x2=x+(j-1.5)*.044
        pole(b,(x,y-.032,z),(x2,y-.052,z-.158-.022*sin(j*6)),.009,cloth)
        for k in range(3):
            xx=x2+.025*sin(k*5+j); yy=y-.055+.020*cos(j+k)
            b.rock((xx,yy,z-.107-k*.048),(.060,.040,.124-.019*k),moss,.75+.08*sin(k+j))
    P(b,x,y-.035,z-.018,.073,.038,.040,cloth,.96)

def door_stairs(b,x,Y,base,w=.91):
    # Open wooden tread assembly grounded on two lower stringers.
    for a in (-1,1):
        pole(b,(x+a*(w*.43),-Y-.661,.078),(x+a*(w*.43),-Y-.081,base-.040),.061,dark)
    for j in range(3):
        y=-Y-.610+j*.179
        z=.133+j*(base-.132)/3
        P(b,x,y,z,w+.044*j,.242,.060,wood,.88-.035*j,grain=0)
        for a in (-1,1):
            P(b,x+a*w*.38,y-.025,z+.030,.023,.026,.017,iron,.78)
    # The return gap to threshold is hidden by a short board that actually bears on the sill.
    P(b,x,-Y-.108,base-.035,w+.105,.218,.066,wood,.85,grain=0)

def dairy(b):
    """A closed warm room and a visibly ventilated whey-draining porch."""
    w,d,h,rise=2.54,4.26,1.74,.80
    X,Y=w/2,d/2
    shell(b,w,d,h,rise,door=.23,base=.347,over=.245,rear=True,steps=False)
    chimney(b,.64,.98,1.98,2.96,.445,.438,.93)
    door_stairs(b,.23,Y,.347,.95)
    herb_braid(b,-.677,-Y-.135,1.35)
    # A continuous glazed-wash stone apron sits directly on the foundation line.
    for j in range(6):
        P(b,X+.175,-1.20+j*.405,.18,.295,.409,.19,stone,.77+.06*sin(j*1.74),taper=.12)
    # Narrow, low roof protects the deeper side space but leaves the tools visible.
    # At X+over the lean top is just *below* the main eave: tucked in, not clipping through.
    lean(b,1.149,2.30,-.82,1.78,1.739,1.472,19,.92)
    deck(b,1.812,.49,1.12,2.40,.266,wood)
    for x in (1.52,2.09):
        for y in (-.57,1.42):pier(b,x,y,.26,.215)
    for x in (1.52,2.021):
        for y in (-.43,1.40):
            P(b,x,y,.658,.115,.114,.796,dark,.86,grain=2)
    for z in (.517,.893):
        for j in range(5):
            P(b,1.762+(j-2)*.120,.46,z,.111,1.83,.062,wood,.94+.024*sin(j*2),grain=1)
        for y in (-.43,1.39):
            P(b,1.77,y,z-.050,.66,.117,.074,dark,.91,grain=0)
    # Aged rind and cut curds, visibly separate from the dark shelf.
    for j,(x,y,z) in enumerate(((1.882,-.18,.554),(1.813,.31,.554),
                               (1.887,1.049,.929),(1.808,.24,.929),(1.88,-.24,.929))):
        b.stick((x,y,z-.004),(x,y,z+.093),.154,.160,rind,.96+.014*j,14)
    # Hand-washed pan and footed draining stand immediately outside the covered bay.
    for x in (1.916,2.2):
        for y in (-1.434,-1.715):
            P(b,x,y,.249,.067,.063,.340,dark,.90,grain=2)
    P(b,2.055,-1.576,.397,.391,.393,.069,wood,.89,grain=0)
    b.stick((2.057,-1.574,.432),(2.057,-1.574,.515),.143,.177,stone,.96,15)
    b.stick((2.057,-1.574,.515),(2.057,-1.574,.529),.161,.161,rind,.73,16)
    ring_at(b,2.063,-1.761,.470,.072)
    # Texture/weather treatment remains restrained around clean dairy work surfaces.
    moss_at(b,[(-.91,-2.331,0),(1.31,-2.155,pi/2),(1.44,1.91,pi/2),(-1.45,.77,pi/2)])

def smithy(b):
    """Stone hearth and dark, open work bay, built for ordinary village tools."""
    # Rear service room with blackened plank wall; the front work area is open.
    shell(b,2.74,2.62,1.94,.98,wall=tar,roofmat=straw,door=0.0,
          window=False,base=.304,over=.23,steps=False)
    chimney(b,.744,-1.91,1.72,2.897,.661,.634,.69)
    for x in (-1.225,1.225):
        pier(b,x,-2.961,.375,.259)
        pole(b,(x,-2.961,.225),(x,-2.961,1.624),.101,dark)
        pole(b,(x,-2.961,1.234),(x*.67,-2.961,1.601),.063,dark)
    P(b,0,-2.961,1.604,2.63,.158,.151,dark,.894,grain=0)
    for k in (-1,1):
        P(b,k*1.23,-2.142,1.622,.151,1.79,.152,dark,.87,grain=1)
    for k in (-1,1):
        roofskin(b,0,k*1.429,-3.178,-1.371,2.437,1.680,17,.908)
        pole(b,(0,-3.18,2.401),(k*1.429,-3.18,1.631),.049,dark)
    pole(b,(0,-3.187,2.501),(0,-1.361,2.501),.050,straw)
    # Sheltered modest soot lip under the forge eave, not a patch on the roof.
    P(b,-.671,-3.03,1.603,.305,.039,.154,wood,.85,grain=0)
    ring_at(b,-.667,-3.057,1.580,.047)
    # Individual flat hearth pavers instead of raised, floating platform.
    for i in range(6):
        for j in range(3):
            x=(i-2.5)*.452+.024*sin(j+i*7)
            y=-2.88+j*.528+.018*cos(i*5+j)
            b.rock((x,y,.106),(.53,.65,.146),stone,.59+.12*sin(i*3+j))
    # Open firebox below the stack, with real dark cavity around its coal bed.
    v0=len(b.v)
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
    for i in range(v0,len(b.v)):
        x,y,z=b.v[i];b.v[i]=(x,y-.167,z)
    # Bench-mounted folded bellows and a real pipe through the hearth cheek.
    for x in (.026,.382):
        P(b,x,-1.959,.283,.094,.111,.419,dark,.86,grain=2)
    P(b,.206,-1.956,.485,.425,.267,.065,dark,.91,grain=0)
    for j in range(4):
        P(b,.222+j*.011,-1.968,.526+j*.031,.392-j*.045,.219-j*.013,.047,tar,.78+.035*sin(2*j),taper=.14)
    pole(b,(.216,-1.962,.65),(-.154,-2.020,.65),.028,bark)
    pole(b,(.339,-1.973,.563),(.657,-1.958,.543),.029,iron)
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

    # Pegs and hanging smith's tongs ought to stay beneath the cover.
    P(b,-.865,-1.395,1.095,.552,.113,.097,dark,.89,grain=0)
    for j in range(3):
        x=-1.009+j*.151
        pole(b,(x,-1.396,1.103),(x,-1.563,1.127),.022,wood)
        ring_at(b,x,-1.550,.995,.038)
        pole(b,(x-.018,-1.551,.964),(x-.047,-1.553,.806),.013,iron)
        pole(b,(x+.018,-1.551,.964),(x+.046,-1.553,.811),.013,iron)
    moss_at(b,[(-1.45,-2.902,0),(1.51,-2.905,0),(1.54,.84,pi/2),(-1.49,.20,pi/2)])

def carpenter(b):
    """Wood joinery room with deep lean-to and hand-cut plank stock."""
    shell(b,2.52,2.85,1.96,1.23,door=-.40,base=.298,over=.22,rear=True,steps=False)
    # Larger area on purpose: a proper joiner's bay instead of a shallow dairy shelf.
    lean(b,1.17,3.22,-1.87,1.48,1.903,1.591,24,.92)
    deck(b,2.196,-.16,1.743,3.14,.208,wood)
    door_stairs(b,-.40,2.85*.5,.298,.933)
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
        P(b,3.43,y,.134,.74,.134,.125,dark,.79,grain=0)
    for j in range(3):
        xx=3.19+j*.222
        b.stick((xx,-.357,.294),(xx,1.263+.086*sin(j*2),.307),
                .098,.103,bark,.89+.032*j,9)
    for j in range(2):
        xx=3.302+j*.222
        b.stick((xx,-.281,.46),(xx,1.208+.122*sin(j*2),.474),
                .096,.099,wood,.95-.07*j,9)
    # A wall tool rail and three pinned peg forms, silhouette readable through bay.
    P(b,1.343,.376,1.293,.123,1.53,.13,dark,.92,grain=1)
    for j in range(6):
        y=-.229+j*.233
        pole(b,(1.345,y,1.295),(1.545,y,1.335),.022,wood)
    # Bench details oriented toward the open frontage: plane, shaving and pegged ruler.
    P(b,1.962,-1.056,.751,.259,.121,.062,bark,.958,grain=0,yaw=.14)
    pole(b,(1.932,-1.060,.780),(1.966,-1.055,.842),.017,iron)
    P(b,1.981,-1.066,.828,.086,.047,.048,dark,.92,grain=0)
    P(b,2.24,-1.085,.756,.209,.066,.028,bark,.93,grain=0,yaw=.31)
    for j in range(5):
        P(b,2.173+j*.033,-1.080+(j-2)*.011,.773,.008,.021,.009,iron,.73,yaw=.30)
    for j in range(7):
        x=2.212+j*.062
        y=-1.475-.091*sin(j*7)
        P(b,x,y,.221,.107,.034,.030,bark,.85+.055*sin(j*2),grain=0,yaw=j*.31)
    moss_at(b,[(-1.365,-1.544,.2),(1.388,1.4,pi/2),(2.979,-1.702,0),(-1.403,.793,pi/2)])
