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
    """A small smith's store and a fully uncovered, round village forge hearth."""
    shell(b,2.42,2.59,1.754,.866,wall=tar,roofmat=straw,door=-.51,
          window=True,base=.293,over=.20,rear=True)
    # Roof's closest edge is y=-1.495. The chimney stands entirely outside it.
    cx,cy=.76,-2.845
    coal=len(_m.mats)
    _m.mats.append(_m.flat("Forge bed | cold charcoal and ash",(.08,.065,.052)))
    ember=len(_m.mats)
    heat=_m.flat("Forge bed | dim warm ember flecks",(.36,.10,.028))
    node=heat.node_tree.nodes.get('Principled BSDF');node.inputs['Emission Color'].default_value=(1,.232,.037,1)
    node.inputs['Emission Strength'].default_value=.46
    _m.mats.append(heat)
    # Irregular apron stones are sunk into grade, no separate floating platform.
    for i in range(7):
        for j in range(5):
            x=-1.37+i*.436+.038*sin(i*3+j*6)
            y=-3.807+j*.472+.057*sin(i*j+1.8)
            if (i,j) in ((0,0),(0,4),(6,4),(5,4),(6,0)):continue
            b.rock((x,y,.09),(.455+.038*cos(j*3),.484,.107+.013*sin(i+j)),stone,.76+.13*sin(i*2.4+j*.73))
    # The lower course is round, with the higher inner bed retaining wall open to the work apron.
    for j in range(13):
        a=(j+.12)*2*pi/13
        b.rock((cx+.611*cos(a),cy+.611*sin(a),.208),
               (.386,.383,.326),stone,.77+.107*cos(j*2))
    for i in range(11):
        a=pi*.18+i*pi*.165
        # The front-most lip is deliberately lower than the taller rear stonework.
        z=.426+.036*sin(a)
        b.rock((cx+.603*cos(a),cy+.603*sin(a),z),
               (.338,.297,.210+.028*sin(i*2)),stone,.78+.13*sin(i*2.9))
    # Open charcoal basin has deep texture and irregular warm glints (scenery only).
    b.stick((cx,cy,.244),(cx,cy,.371),.552,.565,coal,.89,22)
    for j in range(34):
        a=j*2.3999632
        r=.49*((j+.6)/34)**.5
        x=cx+r*cos(a);y=cy+r*sin(a)
        z=.393+.019*sin(j*19.1)+.013*cos(j*2.2)
        b.rock((x,y,z),(.094+.05*sin(j*3.1)**2,.096+.035*cos(j*2)**2,.080),coal,.61+.22*sin(j*2)**2)
        if j%3==0 or j%8==0:
            b.rock((x+.011,y-.017,z+.031),(.045+.023*cos(j*4)**2,.041,.020),ember,.68+.31*cos(j*2)**2)
    # Broad stone rear chamber, with no cover over the fire bed. The squat open flue
    # sits on the chamber's two arches; lower front is physically open to the basin.
    back=cy+.610
    for j in range(5):
        z=.263+.142*j
        for k in range(3):
            x=cx+(k-1)*.296+.029*sin(j*3.3+k)
            P(b,x,back+.238,z,.317,.293,.146,stone,.67+.101*sin(j*3+k),yaw=.014*sin(k+j),taper=.029)
        for side in (-1,1):
            P(b,cx+side*(.417-.012*j),back-.019,z,.218,.363,.147,stone,
              .67+.106*cos(j*2+side),yaw=side*.037,taper=.045)
    # Individual lintel blocks reveal a dark arch mouth, rather than a solid chimney stuck above it.
    for j in range(7):
        a=.21+j*(pi-.42)/6
        x=cx+.38*cos(a)
        z=.691+.232*sin(a)
        P(b,x,back-.199,z,.146,.234,.177,stone,.66+.103*cos(j*5),yaw=.027*sin(j),taper=.072)
    # Low, broad taper in successive bonded courses, narrowing into a live hollow opening.
    low,high=.846,1.917
    for j in range(8):
        t=j/7;z=low+(j+.5)*(high-low)/8
        W=.93-.34*t;D=.638-.068*t
        Y=back+.027
        H=(high-low)/8-.001
        for side in (-1,1):
            # Full-height continuous front and back inward faces meet the open flue.
            for k in (-1,1):
                joint=.011*sin(j*1.82)
                P(b,cx+k*(W*.25+.001)+joint,Y+side*(D*.5-.061),z,
                  W*.5-.003,.129,H,stone,
                  (.65 if j<3 else .84)+.07*sin(j*2.6+k*7+side*2),taper=.044)
            P(b,cx+side*(W*.5-.071),Y,z,.143,D-.244,H,stone,.73+.088*cos(j*1.95+side),taper=.029)
    top_y=back+.027
    for side in (-1,1):
        P(b,cx+side*.263,top_y,1.938,.126,.630,.085,stone,.91)
        P(b,cx,top_y+side*.256,1.938,.414,.120,.085,stone,.92)
    # Proud, readable iron work anvil on a split timber stump. Both are outside the roof.
    x,y=-.724,-3.10
    b.stick((x,y,.106),(x,y,.502),.232,.211,bark,.96,11)
    f=P
    f(b,x,y,.294,.390,.019,.066,iron,.81)
    f(b,x,y,.520,.454,.281,.074,iron,.91)
    f(b,x,y,.623,.267,.199,.148,iron,.94,taper=-.22)
    f(b,x+.018,y,.715,.476,.204,.078,iron,1.0)
    a0=(x-.219,y-.100,.686);a1=(x-.219,y+.101,.686)
    b0=(x-.219,y-.100,.752);b1=(x-.219,y+.101,.752)
    tip=(x-.383,y,.716)
    for m,n,shade in ((a0,a1,.86),(a1,b1,.91),(b1,b0,.97),(b0,a0,.91)):
        b.add([m,n,tip],(0,1,2),iron,shade,[(0,0),(0,1),(1,.5)])
    # Low bench stocked with tongs and scraps, a water tub and a spare log.
    for u in (-1.292,-.713):
        for v in (-2.134,-2.415):
            P(b,u,v,.270,.091,.093,.365,dark,.85,grain=2)
    P(b,-1.002,-2.275,.484,.711,.408,.095,wood,.91,grain=0)
    for j in range(3):
        xx=-1.193+.173*j
        pole(b,(xx,-2.35,.550),(xx+.131,-2.293,.544),.017,iron)
        pole(b,(xx,-2.35,.550),(xx+.122,-2.393,.548),.014,iron)
    for j in range(3):
        b.rock((-1.287+.10*j,-2.183,.545),(.081,.060,.048),iron,.75+.06*j)
    water_x,water_y=-1.354,-3.429
    b.stick((water_x,water_y,.118),(water_x,water_y,.368),.185,.198,wood,.92,14)
    b.stick((water_x,water_y,.234),(water_x,water_y,.273),.196,.197,iron,.88,14)
    b.stick((water_x,water_y,.367),(water_x,water_y,.396),.187,.201,dark,.89,14)
    b.stick((water_x,water_y,.396),(water_x,water_y,.399),.158,.159,coal,.88,14)
    moss_at(b,[(-1.41,-1.20,pi/2),(1.39,.87,pi/2),(1.461,-2.056,pi/2),(-1.51,-2.941,pi/2)])
    # Delivered GLB has no smoke, ignition or operation simulation.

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
