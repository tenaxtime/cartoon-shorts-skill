
def bakery(night):
    real_room('plaster', '#e0b98a', '#7d5236', w=6, deep=3, high=3.2, panel='#7a4a34', gaps=[(-2.4, -1.2, 1.3, 2.5)]); daylight(-1.8, 3.06, 1.3, 1.2, 1.2, 190)
    oven(1.6, 2.5)
    table(-.2, 1.9, 1.7, .7); [loaf(-.8 + i * .32, 1.75 + (i % 2) * .16, .79, .1) for i in range(5)]; [loaf(-.55 + i * .33, 1.86, .9, .1) for i in range(3)]; real_shelf(-.35, 2.86, 1.75, 1.5); real_barrel(-2.4, 2.4, .7, .28, '#b58552'); lantern(.2, 1.5, 2.35, 150, hang=.8)
def ship(night):
    water(1.5, z=-.9); boards(-5, 5, -5, 2.4, '#a5764a', .2); p = Parts('wood')
    [p.slab(-5 + i * .9, 2.4, 0, .1, .1, .85, '#7a5236', .015, grain=2) for i in range(12)]; [p.slab(0, 2.4, z, 10, .16, .1, '#8a5a38', .02, grain=0) for z in (.1, .85)]; p.done()
    lathe('wood', .9, 1.9, 0, [(.17, 0), (.14, 6)], '#8a6040', 24); beam(.9, 1.75, 4.6, 4.4, .13, .13); beam(.9, 1.75, 1.95, 4.2, .12, .12); cloth(.9, 1.7, 2.05, 4.62, 4., 4.1, '#efe4cc', .5, '#c2574a'); [rope((.9 + a * 2.1, 1.75, 4.6), (.9 + a * 3.4, 2.4, .9), .1) for a in (-1, 1)]; [rope((-4, 2.35, .5), (4, 2.35, .5), .05)]
    real_barrel(-1.7, 1.9); real_barrel(-2.35, 1.7, .75, .28); real_crate(2.4, 1.7, .6, turn=.3)
def station(night):
    snow_ground(y0=2.2); paving('#8f8d92', 1.1, y1=2.2, moss=False); q = Parts('paint'); q.slab(0, 1.75, .005, 12, .12, .012, '#e8c33c', .003); q.done()
    rail = Parts('metal'); [rail.slab(0, y, .02, 24, .07, .12, '#5b5f68', .01) for y in (2.9, 4.1)]; rail.done(); [beam(-6 + i * .7, 3.5, -.03, .24, 1.8, .1, '#5f4636') for i in range(18)]
    house(-1.6, 5.6, 3.4, 2.8, '#c9a58a', '#dfe8f4'); [pine(x, y, k, snow=True) for x, y, k in ((1.2, 6.5, 1.3), (2.6, 7.8, 1.7), (4.2, 6.2, 1.4), (-4.6, 7.5, 1.6))]; street_lamp(1.35, 1.95, False); real_sign(-.9, 1.95, 1.25, 'PLATFORM/ONE', .15); real_crate(-2.2, 1.5, .5); real_crate(-2.75, 1.6, .42, turn=.4)
PLACES.update(bakery=bakery, ship=ship, station=station)
