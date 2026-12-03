"""Compact, organic conifer for the nursery/forest-edge mobile scene."""
from math import cos, pi, sin
from random import Random


def spruce(b, x, y, z, h, needle, bark, seed):
    """Build a joined crown from irregular overlapping branch fans.

    Vertex patina is used for cool shadow vs lit needles without extra map slots.
    All dimensions are proportional to h; no ground or shadow baked into the asset.
    """
    rng = Random(seed)
    tau = pi * 2
    phase = rng.uniform(0, tau)
    dx, dy = rng.uniform(-.052, .052), rng.uniform(-.046, .046)

    def stem(t):
        k = t * t + .13 * sin(pi * t)
        return x + h * dx * k, y + h * dy * k, z + h * t

    # Slightly leaning trunk, with the top buried inside the crown (never a spear tip).
    for a, c, ra, rc in ((0, .234, .026, .019), (.225, .542, .020, .011),
                         (.532, .844, .012, .005)):
        b.stick(stem(a), stem(c), ra * h, rc * h, bark, .90, 7)

    # Dark inner foliage joins the fans. Asymmetric lobes keep this from reading
    # as stacked cones if a gap is visible between the branches.
    inner = [(.20, .036), (.30, .124), (.43, .117), (.54, .109),
             (.67, .088), (.79, .071), (.902, .047), (.97, .027)]
    rings = []
    for i, (t, radius) in enumerate(inner):
        sx, sy, sz = stem(t)
        nodes = []
        for k in range(8):
            a = phase + (k + .18 * sin(i * .93)) * tau / 8
            r = radius * h * rng.uniform(.83, 1.22)
            nodes.append((sx + r * cos(a), sy + r * sin(a),
                          sz + rng.uniform(-.021, .021) * h * (1 - t)))
        rings.append(nodes)
    for i, (lo, hi) in enumerate(zip(rings, rings[1:])):
        for j in range(8):
            k = (j + 1) % 8
            b.q([lo[j], lo[k], hi[k], hi[j]], needle,
                .64 + .027 * i + .030 * sin(j * 2.9 + i),
                [(j / 8, i / 8), ((j + 1) / 8, i / 8),
                 ((j + 1) / 8, (i + 1) / 8), (j / 8, (i + 1) / 8)])
    # Tufted instead of geometrically pointed; different needles finish at different heights.
    tx, ty, tz = stem(1.010)
    tips = [(tx + .014 * h, ty, tz), (tx - .011 * h, ty + .008 * h, tz - .009 * h),
            (tx, ty - .017 * h, tz - .018 * h)]
    for j in range(8):
        k = (j + 1) % 8
        b.add([rings[-1][j], rings[-1][k], tips[(j + 1) // 3]], (0, 1, 2), needle,
              .94 + .047 * sin(j * 2.8))

    # Broad branches are pitched blades with a raised midrib, rather than flat planes.
    # Their swept margins each have a different profile so tiers don't form hard rings.
    def fan(t, reach, a, drift, tone):
        sx, sy, sz = stem(t)
        ax, ay = cos(a), sin(a)
        bx, by = -ay, ax
        bend = rng.uniform(-.17, .17)
        flare = rng.uniform(.83, 1.16)
        yturn = rng.uniform(-.02, .02)
        roll = rng.uniform(-.041, .037)
        rows = []
        # v = distance along branch, w = lateral spread, dz = center height trend.
        for j, (v, w, dz) in enumerate(((.11, .084, 0), (.37, .23, -.055),
                                          (.58, .29, -.100), (.79, .18, -.107))):
            v += rng.uniform(-.044, .044)
            sway = bend * v ** 1.45
            # Asymmetric side extent, with cuts between overlapping twig fans.
            l = w * flare * rng.uniform(.72, 1.23)
            r = w * flare * rng.uniform(.72, 1.24)
            jolt = (.009 if j == 2 else -.005) * rng.uniform(.6, 1.3)
            def P(u, f, k):
                return (sx + reach * (u * ax + f * bx), sy + reach * (u * ay + f * by),
                        sz + reach * k)
            rows.append((
                P(v + rng.uniform(-.061, .045), sway - l, dz - .07 + jolt - roll),
                P(v, sway, dz + drift * v - yturn),
                P(v + rng.uniform(-.061, .045), sway + r, dz - .08 - jolt + roll),
            ))
        tip = (sx + reach * (ax + bend * bx), sy + reach * (ay + bend * by),
               sz + reach * (-.026 + drift))
        for j in range(3):
            lo, hi = rows[j:j + 2]
            u, v = j / 4, (j + 1) / 4
            b.q([lo[0], hi[0], hi[1], lo[1]], needle, tone * (.90 + .028 * j),
                [(u, .04), (v, .04), (v, .48), (u, .48)])
            b.q([lo[1], hi[1], hi[2], lo[2]], needle, tone * (1.01 + .027 * j),
                [(u, .48), (v, .48), (v, .96), (u, .96)])
        last = rows[-1]
        b.add([last[0], tip, last[1]], (0, 1, 2), needle, tone * .99,
              [(.75, .04), (1, .51), (.75, .47)])
        b.add([last[1], tip, last[2]], (0, 1, 2), needle, tone * 1.06,
              [(.75, .47), (1, .51), (.75, .96)])

    layers = [(.270, .269, 6), (.399, .236, 7), (.521, .202, 6),
              (.638, .166, 6), (.742, .130, 5), (.838, .094, 4)]
    for i, (t, r, n) in enumerate(layers):
        ang = phase + i * 1.31 + rng.uniform(-.30, .30)
        for j in range(n):
            a = ang + (j + rng.uniform(-.225, .225)) * tau / n
            tt = t + rng.uniform(-.052, .050) * (1 - t)
            reach = r * h * rng.uniform(.79, 1.14)
            tone = .75 + .041 * i + rng.uniform(-.071, .047)
            fan(tt, reach, a, rng.uniform(-.17, .14), tone)
