"""Light, branching Norway-spruce silhouettes for the mobile farm scene."""
from math import cos, pi, sin
from random import Random


def spruce(b, x, y, z, h, needle, bark, seed):
    rng = Random(seed)
    tau = 2 * pi
    phase = rng.uniform(0, tau)
    young = rng.random() < .42
    spread = rng.uniform(.80, .93) if young else rng.uniform(.99, 1.14)
    dx, dy = rng.uniform(-.056, .056), rng.uniform(-.046, .046)

    def stem(t):
        w = t * t + .12 * sin(pi * t)
        return x + h * dx * w, y + h * dy * w, z + h * t

    # Visible trunk stays in shade; woody top ends below the soft green leader.
    thickness = .80 if young else 1.0
    for a, c, ra, rc in ((0, .267, .024, .019), (.257, .57, .020, .010),
                         (.562, .853, .011, .0045)):
        b.stick(stem(a), stem(c), ra * h * thickness, rc * h * thickness, bark, .91, 7)

    # A narrow crown joins the wide sprays around the trunk. Radii become rapidly
    # smaller over the last third; secondary sprays fill in its outer contour.
    inner = [(.198, .032), (.326, .091), (.455, .098), (.588, .082),
             (.714, .072), (.814, .051), (.893, .034), (.967, .016)]
    rings = []
    for i, (t, radius) in enumerate(inner):
        sx, sy, sz = stem(t + (.023 if young and i < 4 else 0))
        ring = []
        for j in range(7):
            a = phase + (j + .17 * cos(i * 1.29)) * tau / 7
            r = radius * h * spread * rng.uniform(.80, 1.21)
            ring.append((sx + r * cos(a), sy + r * sin(a),
                         sz + h * rng.uniform(-.018,.018) * (1 - t)))
        rings.append(ring)
    for i, (lo, hi) in enumerate(zip(rings,rings[1:])):
        for j in range(7):
            k = (j + 1) % 7
            b.q([lo[j],lo[k],hi[k],hi[j]],needle,.72 + .019 * i + .027 * sin(i + j * 2.82))
    top = stem(1.008)
    for j in range(7):
        b.add([rings[-1][j],rings[-1][(j + 1) % 7],top],(0,1,2),needle,.921 + .038 * sin(j * 2.16))

    def branchlet(origin, reach, a, fall, brightness, wide):
        """A tapered spray, broad through the middle and split at both tips."""
        sx, sy, sz = origin
        ax, ay = cos(a), sin(a)
        bx, by = -ay, ax
        def P(u, v, k):
            return sx + reach * (u * ax + v * bx), sy + reach * (u * ay + v * by), sz + reach * (k + fall * u)
        root = P(0,0,0)
        mid = P(.49,.010,.048)
        left = P(.50,-wide,.008)
        right = P(.56,wide,-.010)
        ltip = P(.84,-wide * .49,-.032)
        rtip = P(.87,wide * .35,-.048)
        end = P(1.05,.045,.033)
        for i,verts in enumerate(((root,left,mid),(root,mid,right),(left,ltip,mid),
                                  (mid,ltip,end),(mid,end,rtip),(mid,rtip,right))):
            b.add(verts,(0,1,2),needle,brightness * (.92 + .029 * i))

    def main_spray(t, reach, a, slip, tone, branches, upper):
        root = stem(t)
        sx, sy, sz = root
        ax, ay = cos(a), sin(a)
        bx, by = -ay, ax
        bend = rng.uniform(-.17,.17)
        roll = rng.uniform(-.045,.031)
        width = rng.uniform(.86,1.14)
        # Main branches start slightly upward then arch downward; the bright tiny tips
        # gently lift. Midribs remain under green foliage rather than showing as sticks.
        def P(u, v, k):
            return (sx + reach * (u * ax + v * bx),
                    sy + reach * (u * ay + v * by),
                    sz + reach * (k + slip * u))
        rows=[]
        for j,(u,w,d) in enumerate(((.072,.069,.003),(.362,.209,.064),(.676,.184,-.054),(.848,.091,-.057))):
            u += rng.uniform(-.039,.039)
            bow = bend * u ** 1.4
            rows.append((P(u-.045,bow-w*width*rng.uniform(.77,1.15),d-.076+roll),
                         P(u,bow,d+.018),
                         P(u+.021,bow+w*width*rng.uniform(.81,1.17),d-.064-roll)))
        end=P(1.0,bend,-.014 if upper else -.029)
        for j,(lo,hi) in enumerate(zip(rows,rows[1:])):
            b.q([lo[0],hi[0],hi[1],lo[1]],needle,tone*(.87+.026*j),
                [(j/4,0),((j+1)/4,0),((j+1)/4,.5),(j/4,.5)])
            b.q([lo[1],hi[1],hi[2],lo[2]],needle,tone*(.984+.020*j),
                [(j/4,.5),((j+1)/4,.5),((j+1)/4,1),(j/4,1)])
        lo=rows[-1]
        b.add([lo[0],end,lo[1]],(0,1,2),needle,tone*.99)
        b.add([lo[1],end,lo[2]],(0,1,2),needle,tone*1.037)
        # Thin visible secondaries break the perimeter into three sweeping lobes
        # on selected branches. Every lobe physically starts on the main blade.
        for j in range(branches):
            s = (-1 if j % 2 else 1)
            if roll < 0:
                s = -s
            u = (.50 if j == 0 else .68) + rng.uniform(-.076,.066)
            root2=P(u,bend*u + s*.097,-.018 if j == 0 else -.066)
            side_angle = a + s * rng.uniform(.61,.96)
            branchlet(root2,reach * rng.uniform(.39,.56),side_angle,
                      rng.uniform(-.41,-.22) if not upper else rng.uniform(-.18,-.04),
                      min(1.07,tone*rng.uniform(1.04,1.13)),.225)

    # Reduced low tiers on seedlings, broader lower skirts on mature trees.
    tiers = [(.254,.259,5),(.366,.239,6),(.485,.208,6),(.599,.180,5),
             (.712,.137,5),(.817,.100,4),(.901,.061,3)]
    for i,(t,r,n) in enumerate(tiers):
        if i == 0 and young:
            t, r, n = .301, .242, 4
        angle = phase + 1.41 * i + rng.uniform(-.28,.28)
        for j in range(n):
            a=angle + (j + rng.uniform(-.21,.21)) * tau/n
            tt=t+rng.uniform(-.059,.053)*(1-t)
            reach=r*h*spread*rng.uniform(.80,1.14)
            tone=.788 + .028*i + rng.uniform(-.066,.048)
            branches=(2 if (j+i)%3!=1 else 1) if i<5 else (1 if (j+i)%2 else 0)
            slip=rng.uniform(-.25,-.065) if i<4 else rng.uniform(-.14,.044)
            main_spray(tt,reach,a,slip,tone,branches,i>4)
    # Small fresh sprigs beside the leader serve as a less artificial top cap.
    for j in range(4):
        branchlet(stem(.943 + rng.uniform(-.025,.013)),h*spread*rng.uniform(.032,.049),
                  phase+tau*j/4,rng.uniform(-.10,.035),rng.uniform(.944,1.028),.299)
