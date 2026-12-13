"""Modulární prvky interiérů. Pivot: střed půdorysu na podlaze, čelo modulu míří k −Y (pokud není uvedeno)."""
from bl import Part

# name: (funkce, kolizní kvádry [(x,y,z,w,d,h)], interakční body {název:(x,y,z)}, poznámka k LOD)
MODULES = {}


def module(name, colliders=(), points=None, lod="LOD0 jako dodáno; LOD1 od 12 m kvádr se stejnou barvou"):
    def wrap(fn):
        MODULES[name] = (fn, list(colliders), points or {}, lod)
        return fn
    return wrap


def legs(p, mat, w, d, h, s=.05):
    for x in (-w / 2 + s, w / 2 - s):
        for y in (-d / 2 + s, d / 2 - s):
            p.box(mat, x, y, 0, s, s, h)


@module("table", [(0, 0, 0, 1.4, .8, .75)], {"use": (0, -.7, 0)})
def table(p):
    legs(p, "wood_furniture", 1.4, .8, .72)
    p.box("wood_furniture", 0, 0, .72, 1.4, .8, .035)


@module("chair", [(0, 0, 0, .45, .45, .9)], {"sit": (0, 0, .46)}, "bez LOD do 8 m; dále skrýt nohy")
def chair(p):
    legs(p, "metal_dark", .42, .42, .43, .035)
    p.box("wood_furniture", 0, 0, .43, .45, .45, .035)
    p.box("wood_furniture", 0, .205, .465, .43, .035, .44)


@module("school_desk", [(0, 0, 0, .7, .5, .75)], {"study": (0, .55, 0)})
def school_desk(p):
    legs(p, "metal", .7, .5, .72, .035)
    p.box("wood_furniture", 0, 0, .72, .7, .5, .03)
    p.box("metal", 0, .02, .56, .6, .4, .015)


@module("bed_single", [(0, 0, 0, 1.0, 2.1, .55)], {"sleep": (0, 0, .55), "approach": (-.85, 0, 0)})
def bed_single(p):
    p.box("wood_furniture", 0, 0, .05, 1.0, 2.1, .25)
    p.box("plastic_white", 0, -.02, .3, .94, 2.0, .18)
    p.box("fabric_blue", 0, -.3, .48, .98, 1.4, .07)
    p.box("cream", 0, .72, .48, .6, .38, .11)
    p.box("wood_furniture", 0, 1.07, .0, 1.04, .06, .95)


@module("bed_double", [(0, 0, 0, 1.6, 2.1, .55)], {"sleep": (0, 0, .55), "approach": (-1.15, 0, 0)})
def bed_double(p):
    p.box("wood_furniture", 0, 0, .05, 1.6, 2.1, .25)
    p.box("plastic_white", 0, -.02, .3, 1.54, 2.0, .18)
    p.box("plaster_sage", 0, -.3, .48, 1.58, 1.4, .07)
    for x in (-.4, .4):
        p.box("cream", x, .72, .48, .6, .38, .11)
    p.box("wood_furniture", 0, 1.07, .0, 1.64, .06, 1.0)


@module("wardrobe", [(0, 0, 0, 1.2, .6, 2.1)], {"open": (0, -.75, 0)})
def wardrobe(p):
    p.box("wood_furniture", 0, 0, 0, 1.2, .6, 2.1)
    p.box("metal_dark", 0, -.302, .05, .01, .005, 2.0)
    for x in (-.07, .07):
        p.box("metal", x, -.315, .95, .02, .025, .25)


@module("sofa", [(0, 0, 0, 2.0, .9, .85)], {"sit": (-.45, -.05, .45), "approach": (0, -.85, 0)})
def sofa(p):
    p.box("fabric_blue", 0, 0, .08, 2.0, .9, .34)
    p.box("fabric_blue", 0, .33, .42, 2.0, .24, .43)
    for x in (-.91, .91):
        p.box("fabric_blue", x, -.1, .42, .18, .66, .2)
    for x in (-.41, .41):
        p.box("fabric_blue", x, -.11, .42, .8, .62, .09)


@module("tv_unit", [(0, 0, 0, 1.4, .4, .5)], {"watch": (0, -1.6, 0)})
def tv_unit(p):
    p.box("wood_furniture", 0, 0, 0, 1.4, .4, .45)
    p.box("plastic_black", 0, .05, .45, .3, .2, .03)
    p.box("plastic_black", 0, .08, .48, 1.1, .05, .65)


@module("kitchen_counter", [(0, 0, 0, 2.4, .62, .9)], {"cook": (-.6, -.7, 0), "wash": (.6, -.7, 0)})
def kitchen_counter(p):
    p.box("cream", 0, .02, .1, 2.4, .58, .76)
    p.box("metal_dark", 0, .04, 0, 2.4, .52, .1)
    p.box("wood_furniture", 0, 0, .86, 2.44, .64, .04)
    p.box("plastic_black", -.6, 0, .9, .56, .5, .012)
    for x, y in ((-.74, -.11), (-.46, -.11), (-.74, .12), (-.46, .12)):
        p.cyl("metal_dark", x, y, .912, .08, .008)
    p.box("metal", .6, 0, .9, .6, .45, .012)
    p.cyl("metal", .6, .2, .91, .018, .25)
    p.box("metal", .6, .13, 1.14, .03, .16, .025)
    for x in (-.8, 0, .8):
        p.box("metal", x, -.285, .72, .3, .02, .025)
    p.box("cream", 0, .15, 1.45, 2.4, .32, .7)


@module("fridge", [(0, 0, 0, .65, .65, 1.85)], {"open": (0, -.75, 0)})
def fridge(p):
    p.box("plastic_white", 0, 0, 0, .65, .65, 1.85)
    p.box("metal_dark", 0, -.327, 1.15, .65, .006, .015)
    for z in (.55, 1.3):
        p.box("metal", .24, -.35, z, .03, .035, .45)


@module("toilet", [(0, 0, 0, .4, .65, .8)], {"use": (0, -.6, 0)})
def toilet(p):
    p.cyl("ceramic", 0, -.08, 0, .14, .38)
    p.cyl("ceramic", 0, -.1, .38, .2, .05)
    p.box("ceramic", 0, .22, .38, .4, .18, .4)


@module("washbasin", [(0, 0, 0, .6, .45, .9)], {"wash": (0, -.6, 0)})
def washbasin(p):
    p.cyl("ceramic", 0, .05, 0, .08, .75)
    p.box("ceramic", 0, 0, .75, .6, .45, .14)
    p.box("glass_dark", 0, .215, 1.15, .55, .015, .7)


@module("shower", [(0, .45, 0, .9, .05, 2.0)], {"shower": (0, -.1, 0)})
def shower(p):
    p.box("ceramic", 0, 0, 0, .9, .9, .08)
    p.box("glass", .45, 0, .08, .02, .9, 1.9)
    p.cyl("metal", 0, .42, .9, .015, 1.2)
    p.box("metal", 0, .35, 2.08, .18, .18, .02)


@module("shelf_gondola", [(0, 0, 0, 1.25, .8, 1.6)], {"browse_a": (0, -.8, 0), "browse_b": (0, .8, 0)},
        "zboží sloučit do atlasu; LOD1 od 10 m bez jednotlivých balení")
def shelf_gondola(p):
    p.box("metal", 0, 0, 0, 1.25, .8, .12)
    p.box("metal", 0, 0, .12, 1.25, .05, 1.45)
    colors = ("red", "yellow", "green", "blue", "cream", "plastic_white")
    for level, z in enumerate((.12, .6, 1.05)):
        if level:
            p.box("metal", 0, 0, z - .025, 1.25, .72, .025)
        for side in (-1, 1):
            for i in range(7):
                k = (level * 5 + i * 3 + side) % len(colors)
                h = .18 + .04 * ((i + level) % 4)
                if (i + level) % 3 == 0:
                    p.cyl(colors[k], -.51 + i * .17, side * .22, z, .06, h, 10)
                else:
                    p.box(colors[k], -.51 + i * .17, side * .22, z, .13, .18, h)


@module("shelf_wall", [(0, 0, 0, 1.25, .45, 2.0)], {"browse": (0, -.75, 0)})
def shelf_wall(p):
    p.box("metal", 0, .2, 0, 1.25, .05, 2.0)
    for level, z in enumerate((.1, .55, 1.0, 1.45)):
        p.box("metal", 0, 0, z, 1.25, .45, .025)
        for i in range(8):
            colors = ("red", "yellow", "green", "blue", "cream")
            p.box(colors[(i + 2 * level) % 5], -.525 + i * .15, -.02, z + .025, .11, .22, .2 + .03 * (i % 3))


@module("cooler", [(0, 0, 0, 1.25, .7, 2.0)], {"open": (0, -.85, 0)})
def cooler(p):
    p.box("plastic_white", 0, .05, 0, 1.25, .6, 2.0)
    for z in (.35, .75, 1.15, 1.55):
        for i in range(7):
            p.cyl(("plastic_white", "blue", "green")[(i + int(z * 4)) % 3], -.5 + i * .166, -.2, z, .045, .26, 10)
    p.box("glass", 0, -.33, .15, 1.2, .02, 1.75)
    p.box("metal", 0, -.345, .15, .025, .03, 1.75)


@module("checkout", [(0, 0, 0, 1.8, .7, .9)], {"cashier": (0, .7, 0), "customer": (0, -.75, 0), "scan": (-.3, 0, .93)})
def checkout(p):
    p.box("red", 0, 0, 0, 1.8, .7, .86)
    p.box("metal", 0, 0, .86, 1.84, .74, .04)
    p.box("rubber", -.45, -.02, .9, .8, .4, .012)
    p.box("plastic_black", .45, .12, .9, .28, .22, .09)
    p.box("plastic_black", .45, .15, .99, .03, .03, .22)
    p.box("plastic_black", .45, .15, 1.18, .34, .035, .24)
    p.box("plastic_black", .1, -.24, .9, .1, .16, .04)


@module("bench", [(0, 0, 0, 1.8, .55, .85)], {"sit": (-.45, 0, .45), "approach": (0, -.7, 0)})
def bench(p):
    for x in (-.8, .8):
        p.box("metal_dark", x, 0, 0, .07, .5, .42)
    for i in range(3):
        p.box("wood_furniture", 0, -.17 + i * .17, .42, 1.8, .14, .035)
    for i in range(2):
        p.box("wood_furniture", 0, .25, .58 + i * .15, 1.8, .03, .11)


@module("ticket_machine", [(0, 0, 0, .8, .6, 1.8)], {"buy_ticket": (0, -.75, 0)})
def ticket_machine(p):
    p.box("blue", 0, 0, 0, .8, .6, 1.8)
    p.box("glass_dark", 0, -.305, 1.1, .5, .012, .38)
    p.box("metal", 0, -.32, .85, .55, .05, .12)
    p.box("yellow", 0, -.303, 1.58, .7, .008, .14)


@module("info_board", [], {"read": (0, -.8, 0)})
def info_board(p):
    p.box("metal_dark", 0, 0, 1.2, 1.3, .05, .85)
    p.box("trim", 0, -.028, 1.25, 1.2, .006, .75)
    for i in range(7):
        p.box("metal_dark", 0, -.033, 1.35 + i * .08, 1.05, .002, .018)


@module("blackboard", [], {"teach": (0, -.8, 0)})
def blackboard(p):
    p.box("board", 0, 0, .9, 3.0, .04, 1.2)
    p.box("wood_furniture", 0, -.04, .86, 3.06, .1, .04)


@module("office_desk", [(0, 0, 0, 1.4, .7, .75)], {"work": (0, -.65, 0)})
def office_desk(p):
    legs(p, "metal", 1.4, .7, .72, .04)
    p.box("wood_furniture", 0, 0, .72, 1.4, .7, .03)
    p.box("plastic_black", 0, .18, .75, .22, .16, .015)
    p.box("plastic_black", 0, .2, .76, .04, .04, .16)
    p.box("plastic_black", 0, .2, .88, .6, .03, .36)
    p.box("plastic_black", 0, -.12, .75, .42, .15, .02)


@module("car_lift", [(-1.45, 0, 0, .28, .4, 2.6), (1.45, 0, 0, .28, .4, 2.6)], {"operate": (-1.9, -.4, 0)},
        "bez LOD1; zvedací ramena jako samostatný pohyblivý díl doplnit v enginu")
def car_lift(p):
    for x in (-1.45, 1.45):
        p.box("metal_dark", x, 0, 0, .45, .55, .03)
        p.box("blue", x, 0, 0, .28, .4, 2.6)
        for dy, sx in ((-.55, 1), (.55, 1)):
            p.box("yellow", x + (-.45 if x > 0 else .45), dy * .9, .12, .9, .12, .09)
        p.box("metal_dark", x + (-.16 if x > 0 else .16), 0, .1, .05, .25, 1.0)


@module("workbench", [(0, 0, 0, 2.0, .75, .9)], {"repair": (0, -.75, 0)})
def workbench(p):
    legs(p, "metal_dark", 2.0, .75, .85, .07)
    p.box("metal", 0, 0, .85, 2.0, .75, .06)
    p.box("metal_dark", 0, .355, .91, 2.0, .04, .9)
    for i in range(9):
        p.box("metal", -.8 + i * .2, .325, 1.2 + .1 * (i % 3), .04, .02, .3)
    p.box("red", .6, 0, .91, .45, .25, .18)


@module("tyre_stack", [(0, 0, 0, .65, .65, .9)], {"take": (0, -.7, 0)})
def tyre_stack(p):
    for i in range(4):
        p.cyl("rubber", 0, 0, i * .22, .32, .2, 18)
        p.cyl("zinc", 0, 0, i * .22 + .2, .17, .006, 18)


@module("ceiling_light", [], {"switch": (0, 0, 0)}, "emisivní panel; světelný zdroj přidat v enginu")
def ceiling_light(p):
    p.box("plastic_white", 0, 0, -.06, 1.0, .3, .06)
    p.box("light_emit", 0, 0, -.068, .94, .24, .008)


@module("plant", [(0, 0, 0, .4, .4, 1.0)], {"water": (0, -.55, 0)})
def plant(p):
    p.cyl("brick", 0, 0, 0, .18, .35)
    p.cyl("frame_brown", 0, 0, .35, .02, .35)
    for x, y, z, r in ((0, 0, .65, .2), (.12, .06, .55, .13), (-.11, -.05, .58, .14), (0, .02, .88, .12)):
        p.cyl("leaf", x, y, z, r, .14, 8)


@module("backpack", [], {"pick_up": (0, -.4, 0)})
def backpack(p):
    p.box("red", 0, 0, 0, .32, .18, .42)
    p.box("metal_dark", 0, -.095, .04, .26, .03, .2)


def door(p, width=.9, height=2.05):
    """Zárubeň + křídlo; pivot křídla je u pantu (−w/2). Vytváří se jako dva objekty."""
    frame = Part()
    for x in (-width / 2 - .035, width / 2 + .035):
        frame.box("trim", x, 0, 0, .07, .2, height + .07)
    frame.box("trim", 0, 0, height, width + .14, .2, .07)
    leaf = Part()
    leaf.box("wood_furniture", width / 2, 0, .005, width - .01, .045, height - .01)
    for z in (.25, 1.15):
        leaf.box("frame_brown", width / 2, -.026, z, width - .25, .008, .65)
    for y in (-.06, .06):
        leaf.box("metal", width - .12, y, 1.0, .14, .03, .025)
    return frame, leaf


def window(p, width=1.2, height=1.3, sill=.9, frame="trim"):
    for x in (-width / 2 + .03, 0, width / 2 - .03):
        p.box(frame, x, 0, sill, .06, .09, height)
    for z in (sill, sill + height * .68, sill + height - .06):
        p.box(frame, 0, 0, z, width, .09, .06)
    p.box("glass", 0, 0, sill + .03, width - .08, .012, height - .08)
    p.box("trim", 0, -.11, sill - .04, width + .12, .16, .04)
