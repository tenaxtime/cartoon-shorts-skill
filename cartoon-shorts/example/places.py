def nails(x=0, y=0): studs([(x, y, .28 + j * .32) for j in range(9)])   # one row up the wall, so the rows can appear one by one
# Places and props that belong to this Short only. Everything in scene.py and real.py can be used here (references/places.md lists the parts).
def nail_cell(night):
    open_ = S.get('open', False); real_room('planks', '#a8623a', '#7d5236', w=4.6, deep=2.6, high=3.1, beams='#5a3826')
    S.get('nails', True) and [nails(-2.18 + i * .24, 2.603) for i in range(19)]   # far too many nails
    open_ and (box(1.2, 2.575, 0, .8, .01, 1.75, '#5fa9e6', 0, glow=.3), box(1.2, 2.565, 0, .8, .01, .95, '#93a9ba', 0, glow=.2), box(1.2, 2.555, 0, .8, .01, .42, '#6f9038', 0, glow=.2)); real_door(1.2, 2.5, .8, 1.75, open_=open_)
    lantern(-.5, 1.3, 2.35, 260, hang=.6); lamp(.2, -.8, 2.2, 45, '#ffcf9a', .5); open_ and lamp(1.2, 1.9, 1.2, 60, '#fff0d0', .3)
PLACES['nail_cell'] = nail_cell

def hole_wall(night):   # the prison wall from outside, with the hole he just made
    R_ = random.Random(4); G = [(-.62 + R_.uniform(-.1, .1), .62 + R_.uniform(-.12, .12), z, z + .28) for z in (0, .28, .56, .84, 1.12, 1.4)] + [(-.4, .3, 1.68, 1.96)]
    stone_wall(-7, 7, 2.2, 3.08, '#c3d2da', block=(.7, .28), gaps=G); wire(-7, 7, 2.4, 3.23)
    Parts('dirt').slab(0, 0, -.5, 40, 60, .48, '#6d8a3a').done(); meadow(-6, 6, -4.5, 2.1, 15000, .2); paving(y0=2.7, y1=9, moss=False)
    rubble(0, 1.7, 26, 1.5); rock(-.95, 1.6, .2); rock(.9, 1.75, .24); rock(1.3, 1.2, .13); [real_tree(x, 12, 1.7) for x in (-3.4, .6, 4.2)]
PLACES['hole_wall'] = hole_wall

def plug(x=0, y=0): stone_wall(-.78, .78, 2.19, 1.97, '#c3d2da', block=(.52, .28), coping=False)   # the bit of wall he is about to come through

# He dresses the pickaxe one piece at a time, so each piece is its own prop. All inked like the people.
def tool(x=0, y=0):
    def draw(g):
        g.shape(sm([(-11, 0), (11, 0), (10, -300), (11, -640), (-11, -640), (-10, -300)], 3), lit3('#b5763c', 14), 8)
        g.shape(sm([(-196, -528), (-146, -602), (-70, -640), (0, -650), (70, -640), (146, -602), (196, -528), (126, -570), (60, -590), (0, -594), (-60, -590), (-126, -570)]), down('#aeb9cf', -650, -540), 8)
        g.line(q2((-150, -596), (-70, -632), (20, -636)), 5, '#eef3fb')
    drawn(x, y, draw)
def shirt(x=0, y=0):
    def draw(g):
        for s_ in (-1, 1):   # empty sleeves, hanging
            g.shape(sm([(s_ * 40, -500), (s_ * 78, -484), (s_ * 122, -392), (s_ * 130, -330), (s_ * 84, -322), (s_ * 72, -384), (s_ * 40, -430)]), sh('#22b8a0', .18 if s_ < 0 else -.22), 8); g.line(q2((s_ * 127, -350), (s_ * 104, -338), (s_ * 80, -342)), 3, sh('#22b8a0', -.5))
        draw_body(g.pen, {'shirt': '#22b8a0', 'print': 'arrows'}, .17, .73, 1.27, lambda u, v: (u, v), (0, 0)); HS[0] = 1
        g.shape(sm([(-34, -504), (0, -512), (34, -504), (0, -488)]), sh('#22b8a0', -.45), 5)   # the empty collar
    drawn(x, y, draw)
def tool_hat(x=0, y=0):
    def draw(g): g.push(4, -612, -.06, .56, .56); draw_hat(g, 'wide', '#8a5a34', '#e8333f', None); g.pop()
    drawn(x, y, draw)
PROPS.update(tool=tool, shirt=shirt, tool_hat=tool_hat, nails=nails, plug=plug)
