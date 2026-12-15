"""Vybavení a detaily, které dělají místnosti obydlené. Instancují se jen do interiérů (ne do knihovny Modules,
jejíž počet hlídá integrační test). Pivot: střed půdorysu; nástěnné prvky mají zadní stranu v y=0 a míří k −Y."""
from bl import Part

# název: (funkce, kolizní kvádry [(x,y,z,w,d,h)])
DECOR = {}


def decor(name, colliders=()):
    def wrap(fn):
        DECOR[name] = (fn, list(colliders))
        return fn
    return wrap


BOOKS = ("red", "blue", "green", "cream", "yellow", "frame_brown", "plastic_white")


@decor("radiator")
def radiator(p):
    p.box("plastic_white", 0, -.04, .22, 1.0, .02, .5)
    for i in range(14):
        p.box("plastic_white", -.47 + i * .072, -.07, .2, .045, .045, .54)
    for x in (-.4, .4):
        p.cyl("metal", x, -.05, 0, .012, .22, 8)


@decor("curtains")
def curtains(p):
    p.box("metal_dark", 0, -.1, 2.33, 2.1, .02, .02)
    for side in (-1, 1):
        for i in range(5):
            p.box("fabric_blue" if i % 2 else "cream", side * (.66 + i * .07), -.09 - .015 * (i % 2), .35, .075, .035, 1.98)


@decor("rug")
def rug(p):
    p.box("cream", 0, 0, 0, 2.2, 1.5, .008)
    p.box("fabric_blue", 0, 0, .008, 1.95, 1.25, .004)
    p.box("cream", 0, 0, .012, 1.7, 1.0, .002)


@decor("bath_mat")
def bath_mat(p):
    p.box("fabric_blue", 0, 0, 0, .7, .45, .015)


@decor("picture")
def picture(p):
    p.box("frame_brown", 0, -.02, 0, .72, .035, .52)
    p.box("cream", 0, -.04, .03, .66, .006, .46)
    p.box("blue", 0, -.045, .26, .5, .004, .16)
    p.box("green", -.06, -.047, .09, .38, .004, .17)
    p.cyl("yellow", .18, -.05, .37, .055, .004, 16, "Y")


@decor("poster")
def poster(p):
    p.box("plastic_white", 0, -.006, 0, .6, .008, .85)
    p.box("red", 0, -.012, .68, .5, .004, .1)
    for i in range(8):
        p.box("metal_dark", 0, -.012, .08 + i * .065, .46, .003, .014)


@decor("wall_map")
def wall_map(p):
    p.box("frame_brown", 0, -.015, 0, 1.6, .025, 1.05)
    p.box("cream", 0, -.03, .04, 1.52, .006, .97)
    for x, z, w, h, mat in ((-.45, .45, .45, .35, "green"), (.05, .55, .35, .3, "yellow"), (.42, .3, .4, .42, "green"),
                            (-.2, .18, .3, .2, "yellow")):
        p.box(mat, x, -.035, z, w, .003, h)
    p.box("blue", 0, -.037, .12, 1.3, .003, .035)


@decor("clock")
def clock(p):
    p.cyl("plastic_black", 0, -.02, .16, .17, .03, 24, "Y")
    p.cyl("plastic_white", 0, -.04, .16, .15, .01, 24, "Y")
    p.box("plastic_black", 0, -.048, .155, .014, .004, .11)
    p.box("plastic_black", .04, -.048, .155, .09, .004, .012)


@decor("mirror")
def mirror(p):
    p.box("metal", 0, -.012, 0, .62, .02, .82)
    p.box("glass_dark", 0, -.025, .03, .56, .006, .76)


@decor("backsplash")
def backsplash(p):
    for i in range(24):
        for j in range(5):
            p.box("ceramic", -1.15 + i * .1, -.006, .92 + j * .1, .094, .01, .094)


@decor("bookshelf", [(0, 0, 0, .9, .32, 1.9)])
def bookshelf(p):
    for x in (-.44, .44):
        p.box("wood_furniture", x, 0, 0, .025, .32, 1.9)
    p.box("wood_furniture", 0, .15, 0, .9, .02, 1.9)
    for level in range(5):
        z = .04 + level * .4
        p.box("wood_furniture", 0, 0, z, .88, .31, .025)
        if level < 4:
            x = -.4
            i = level * 3
            while x < .36:
                width = .03 + .012 * (i % 3)
                p.box(BOOKS[(i * 5 + level) % len(BOOKS)], x + width / 2, -.02, z + .025, width, .22,
                      .24 + .025 * ((i * 7) % 4))
                x += width + .004
                i += 1


@decor("nightstand", [(0, 0, 0, .45, .4, .5)])
def nightstand(p):
    p.box("wood_furniture", 0, 0, 0, .45, .4, .5)
    p.box("metal", 0, -.21, .34, .12, .02, .02)
    p.cyl("metal_dark", 0, 0, .5, .07, .02)
    p.cyl("metal_dark", 0, 0, .52, .012, .2)
    p.cyl("light_emit", 0, 0, .7, .1, .15, 16)


@decor("floor_lamp", [(0, 0, 0, .35, .35, 1.7)])
def floor_lamp(p):
    p.cyl("metal_dark", 0, 0, 0, .16, .03, 20)
    p.cyl("metal_dark", 0, 0, .03, .014, 1.45, 8)
    p.cyl("light_emit", 0, 0, 1.45, .17, .24, 20)


@decor("coat_rack", [(0, -.12, 0, .9, .25, 1.8)])
def coat_rack(p):
    p.box("wood_furniture", 0, -.015, 1.55, .9, .03, .12)
    for i, mat in enumerate(("blue", None, "red", None)):
        x = -.33 + i * .22
        p.box("metal", x, -.05, 1.6, .02, .06, .02)
        if mat:
            p.box(mat, x, -.12, .9, .26, .11, .7)
    p.box("wood_furniture", 0, -.13, 0, .9, .24, .12)
    for x in (-.22, .18):
        p.box("plastic_black", x, -.13, .12, .24, .2, .1)


@decor("trash_bin", [(0, 0, 0, .3, .3, .45)])
def trash_bin(p):
    p.cyl("metal", 0, 0, 0, .15, .45, 16)
    p.cyl("plastic_black", 0, 0, .45, .155, .02, 16)


@decor("tableware")
def tableware(p):
    for x, y in ((-.35, 0), (.35, 0)):
        p.cyl("ceramic", x, y, 0, .12, .012, 20)
        p.cyl("ceramic", x + .18, y + .08, 0, .042, .095, 14)
    p.cyl("blue", 0, .02, 0, .11, .06, 18)
    for x, y in ((-.04, 0), (.04, .02), (0, -.03)):
        p.cyl("red" if x < 0 else "yellow", x, y, .05, .037, .05, 10)


@decor("desk_supplies")
def desk_supplies(p):
    p.box("blue", -.08, 0, 0, .21, .29, .012)
    p.box("plastic_white", -.08, 0, .012, .2, .28, .006)
    p.box("red", .16, .04, 0, .05, .2, .035)
    p.box("yellow", .09, -.03, 0, .008, .17, .008)


@decor("papers")
def papers(p):
    p.box("plastic_white", 0, 0, 0, .21, .29, .018)
    p.box("metal_dark", 0, .05, .018, .15, .004, .001)
    p.cyl("red", .2, .02, 0, .042, .095, 14)


@decor("basket_stack", [(0, 0, 0, .5, .4, .7)])
def basket_stack(p):
    for i in range(5):
        p.box("red", 0, 0, i * .12, .48, .34, .09)
    for x in (-.2, .2):
        p.box("metal", x, 0, .57, .015, .015, .1)
    p.box("metal", 0, 0, .67, .41, .02, .02)


@decor("produce_stand", [(0, 0, 0, 1.3, .8, 1.0)])
def produce_stand(p):
    for x in (-.6, .6):
        for y in (-.34, .34):
            p.box("frame_brown", x, y, 0, .05, .05, .62)
    for col, (mat, radius) in enumerate((("red", .048), ("yellow", .042), ("green", .055))):
        x = -.42 + col * .42
        for row, (y, z) in enumerate(((-.2, .62), (.14, .74))):
            p.box("wood_furniture", x, y, z, .4, .34, .03)
            for dx in (-.19, .19):
                p.box("wood_furniture", x + dx, y, z, .02, .34, .12)
            p.box("wood_furniture", x, y - .16, z, .4, .02, .1)
            for i in range(4):
                for j in range(3):
                    p.cyl(mat, x - .135 + i * .09, y - .09 + j * .09, z + .03 + .01 * ((i + j + row) % 2), radius,
                          radius * 1.6, 10)


@decor("bread_rack", [(0, 0, 0, 1.0, .45, 1.6)])
def bread_rack(p):
    for x in (-.49, .49):
        p.box("frame_brown", x, 0, 0, .03, .45, 1.6)
    p.box("wood_furniture", 0, .2, 0, .98, .03, 1.6)
    for level in range(4):
        z = .25 + level * .36
        p.box("wood_furniture", 0, 0, z, .96, .43, .025)
        p.box("wood_furniture", 0, -.21, z + .025, .96, .02, .07)
        for i in range(4):
            if (i + level) % 3 == 2:
                for dx in (-.05, .05):
                    p.cyl("frame_brown", -.33 + i * .22 + dx, -.02, z + .065, .035, .28, 10, "Y")
            else:
                p.box("wood_furniture" if i % 2 else "frame_brown", -.33 + i * .22, -.02, z + .025, .17, .27, .09)


@decor("hanging_sign")
def hanging_sign(p):
    for x in (-.35, .35):
        p.cyl("metal", x, 0, 0, .004, .45, 6)
    p.box("green", 0, 0, -.28, .9, .03, .28)
    for i, w in enumerate((.6, .42)):
        p.box("plastic_white", 0, -.018, -.12 - i * .09, w, .004, .035)


@decor("tool_cabinet", [(0, 0, 0, .9, .5, 1.0)])
def tool_cabinet(p):
    p.box("red", 0, 0, .1, .9, .5, .86)
    p.box("metal_dark", 0, 0, .96, .94, .54, .04)
    for i in range(5):
        p.box("metal", 0, -.26, .18 + i * .155, .78, .015, .022)
    for x in (-.37, .37):
        for y in (-.18, .18):
            p.cyl("rubber", x, y, .06, .06, .04, 12, "X")
            p.box("metal_dark", x, y, .06, .04, .04, .04)


@decor("compressor", [(0, 0, 0, .9, .45, .9)])
def compressor(p):
    p.cyl("blue", 0, 0, .35, .2, .85, 20, "X")
    for x in (-.28, .28):
        p.box("metal_dark", x, 0, 0, .08, .34, .18)
    p.box("metal_dark", -.1, 0, .54, .32, .26, .2)
    p.cyl("metal", .2, 0, .54, .09, .18, 16)
    p.cyl("metal", .34, -.1, .56, .05, .03, 16, "Y")


@decor("oil_drum", [(0, 0, 0, .6, .6, .9)])
def oil_drum(p):
    p.cyl("green", 0, 0, 0, .29, .88, 24)
    for z in (.02, .3, .58, .85):
        p.cyl("metal_dark", 0, 0, z, .3, .025, 24)


@decor("hose_reel")
def hose_reel(p):
    p.cyl("metal_dark", 0, -.03, .25, .06, .06, 12, "Y")
    p.cyl("rubber", 0, -.09, .25, .25, .07, 28, "Y")
    p.cyl("yellow", 0, -.135, .25, .1, .02, 20, "Y")


@decor("tool_panel")
def tool_panel(p):
    p.box("metal", 0, -.015, 0, 1.8, .025, .9)
    for i in range(12):
        x = -.78 + i * .142
        h = .2 + .07 * (i % 4)
        p.box("metal_dark", x, -.04, .72 - h, .025, .02, h)
        p.box("red" if i % 3 == 0 else "metal_dark", x, -.045, .7, .07, .03, .09)


@decor("whiteboard")
def whiteboard(p):
    p.box("metal", 0, -.012, 0, 1.5, .02, .95)
    p.box("plastic_white", 0, -.025, .03, 1.44, .006, .89)
    p.box("metal", 0, -.06, 0, .9, .08, .02)
    for i, (w, mat) in enumerate(((.7, "blue"), (.5, "metal_dark"), (.85, "metal_dark"), (.4, "red"))):
        p.box(mat, -.62 + w / 2, -.03, .7 - i * .13, w, .002, .018)


@decor("printer_stand", [(0, 0, 0, .7, .55, 1.0)])
def printer_stand(p):
    p.box("wood_furniture", 0, 0, 0, .7, .55, .65)
    p.box("plastic_white", 0, 0, .65, .55, .45, .25)
    p.box("plastic_black", 0, -.228, .74, .35, .008, .03)
    p.box("plastic_white", 0, .12, .9, .4, .18, .04)
