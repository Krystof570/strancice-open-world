"""Dispozice sedmi interiérů. Lokální souřadnice: počátek v JZ rohu, X podél délky, Y do hloubky, metry.

Všechny dispozice jsou FIKTIVNÍ (neověřené). Domácnosti nejsou spojeny se skutečnými obyvateli ani domy.
Stěny: 'S' y=0, 'N' y=d, 'W' x=0, 'E' x=w; otvory (offset středu podél stěny, šířka, typ).
Příčky: (x0, y0, x1, y1, [dveře jako offset od začátku]).
Umístění: (modul, x, y, otočení ve stupních).
"""

ROOMS = {
    "grocery": dict(
        title="Malé potraviny (skutečná adresa, fiktivní dispozice)", location="str-potraviny-bala",
        w=12.0, d=9.0, h=3.0, floor="floor_tile", wall="plaster_white",
        openings={"S": [(2.0, 1.2, "door"), (5.5, 2.4, "shopwindow"), (9.0, 2.4, "shopwindow")]}, partitions=[],
        items=[("checkout", 4.3, 2.0, 0), ("shelf_gondola", 4.0, 4.6, 0), ("shelf_gondola", 5.25, 4.6, 0),
               ("shelf_gondola", 7.9, 4.6, 0), ("shelf_gondola", 9.15, 4.6, 0), ("shelf_wall", 1.6, 8.6, 0),
               ("shelf_wall", 2.85, 8.6, 0), ("shelf_wall", 4.1, 8.6, 0), ("shelf_wall", 5.35, 8.6, 0),
               ("cooler", 8.2, 8.45, 0), ("cooler", 9.45, 8.45, 0), ("cooler", 10.7, 8.45, 0),
               ("shelf_wall", 11.6, 2.8, -90), ("shelf_wall", 11.6, 4.05, -90), ("plant", .5, .6, 0)]),
    "classroom": dict(
        title="Reprezentativní fiktivní učebna", location="str-zs-emila-kolbena",
        w=9.0, d=7.0, h=3.2, floor="floor_wood", wall="plaster_white",
        openings={"W": [(1.2, .9, "door")], "S": [(2.0, 1.6, "window"), (4.5, 1.6, "window"), (7.0, 1.6, "window")]},
        partitions=[],
        items=[("blackboard", 8.9, 3.5, -90), ("office_desk", 7.4, 5.5, 90), ("chair", 8.1, 5.5, -90),
               *[("school_desk", x, y, -90) for x in (2.4, 3.9, 5.4) for y in (1.5, 2.8, 4.3, 5.6)],
               *[("chair", x - .5, y, 90) for x in (2.4, 3.9, 5.4) for y in (1.5, 2.8, 4.3, 5.6)],
               ("wardrobe", .7, 6.65, 0), ("plant", 8.5, .5, 0)]),
    "waiting_room": dict(
        title="Nádražní čekárna (fiktivní dispozice)", location="str-nadrazi",
        w=8.0, d=6.0, h=3.4, floor="floor_tile", wall="plaster_ochre",
        openings={"S": [(4.0, 1.4, "door"), (1.5, 1.2, "window"), (6.5, 1.2, "window")],
                  "N": [(4.0, 1.4, "door")]}, partitions=[],
        items=[("bench", .45, 2.0, 90), ("bench", .45, 4.0, 90), ("bench", 7.55, 2.0, -90), ("bench", 7.55, 4.0, -90),
               ("ticket_machine", 1.4, 5.6, 0), ("info_board", 6.4, 5.93, 0), ("plant", 7.5, 5.4, 0)]),
    "student_home": dict(
        title="Rodinný dům studenta (fiktivní)", location=None,
        w=10.0, d=8.0, h=2.7, floor="floor_wood", wall="plaster_white",
        openings={"S": [(1.2, 1.0, "door"), (3.8, 1.6, "window"), (8.0, 1.4, "window")],
                  "N": [(2.0, 1.4, "window"), (8.0, 1.4, "window")], "E": [(2.0, 1.2, "window")]},
        partitions=[(6.0, 0, 6.0, 8.0, [2.0, 5.6]), (6.0, 4.4, 10.0, 4.4, []),
                    (0, 5.0, 6.0, 5.0, [4.9])],
        items=[("sofa", 3.3, 2.2, 0), ("tv_unit", 3.3, .35, 180), ("table", 1.3, 3.2, 90), ("chair", .5, 3.2, 90),
               ("chair", 2.05, 3.2, -90), ("kitchen_counter", 2.0, 4.6, 0), ("fridge", 3.6, 4.55, 0),
               ("bed_single", 9.3, 6.8, 0), ("wardrobe", 6.45, 7.0, 90), ("office_desk", 8.0, 4.85, 180),
               ("chair", 8.0, 5.55, 0), ("backpack", 9.0, 4.8, 0),
               ("bed_double", 8.6, 2.6, -90), ("wardrobe", 7.2, .4, 180),
               ("toilet", .5, 7.4, 0), ("washbasin", 1.6, 7.7, 0), ("shower", 2.9, 7.5, 0),
               ("shelf_wall", 5.65, 6.6, -90), ("plant", 5.5, .5, 0)]),
    "adult_flat": dict(
        title="Byt dospělého hráče 2+kk (fiktivní)", location=None,
        w=8.0, d=6.5, h=2.7, floor="floor_wood", wall="plaster_sage",
        openings={"S": [(1.0, .9, "door"), (3.4, 1.6, "window")], "N": [(2.2, 1.4, "window"), (6.8, 1.2, "window")]},
        partitions=[(5.0, 0, 5.0, 6.5, [2.0, 4.6]), (5.0, 3.2, 8.0, 3.2, [])],
        items=[("kitchen_counter", 1.6, 6.15, 0), ("fridge", 3.3, 6.1, 0), ("table", 1.3, 4.3, 0),
               ("chair", 1.0, 3.55, 180), ("chair", 1.7, 5.0, 0), ("sofa", 3.2, 2.5, 0), ("tv_unit", 3.2, .3, 180),
               ("bed_double", 6.9, 5.35, 0), ("wardrobe", 6.4, 3.55, 180),
               ("shower", 7.45, .55, 180), ("toilet", 6.2, .5, 180), ("washbasin", 7.7, 2.2, -90),
               ("plant", 4.5, 6.0, 0)]),
    "workplace": dict(
        title="Pracoviště – malá kancelář (fiktivní)", location=None,
        w=8.0, d=6.0, h=2.9, floor="floor_tile", wall="plaster_white",
        openings={"S": [(1.0, 1.0, "door"), (4.0, 1.8, "window"), (6.5, 1.4, "window")],
                  "N": [(2.0, 1.4, "window"), (6.0, 1.4, "window")]}, partitions=[],
        items=[("office_desk", 2.6, 2.4, 0), ("chair", 2.6, 1.7, 180), ("office_desk", 5.4, 2.4, 0),
               ("chair", 5.4, 1.7, 180), ("office_desk", 2.6, 4.6, 0), ("chair", 2.6, 3.9, 180),
               ("office_desk", 5.4, 4.6, 0), ("chair", 5.4, 3.9, 180), ("wardrobe", 7.6, 4.0, -90),
               ("kitchen_counter", .35, 3.6, 90), ("info_board", 4.0, 5.93, 0), ("plant", 7.5, .5, 0)]),
    "garage": dict(
        title="Jednoduchý autoservis (fiktivní dispozice)", location="str-autoservis-voboril",
        w=10.0, d=8.0, h=4.0, floor="floor_concrete", wall="brick",
        openings={"S": [(4.0, 3.2, "gate"), (8.5, .9, "door")], "E": [(5.5, 1.4, "window")],
                  "W": [(5.5, 1.4, "window")]}, partitions=[],
        items=[("car_lift", 4.0, 4.0, 0), ("workbench", 2.0, 7.55, 0), ("workbench", 4.3, 7.55, 0),
               ("tyre_stack", 7.0, 7.5, 0), ("tyre_stack", 7.8, 7.5, 0), ("shelf_wall", 9.65, 3.0, -90),
               ("office_desk", 8.8, 6.0, -90), ("chair", 8.1, 6.0, 90)]),
}

# Vybavení z decor.py: (prvek, x, y, z, otočení). Nástěnné prvky: S stěna yaw 180, N 0, W 90, E -90.
DECOR_ITEMS = {
    "grocery": [("produce_stand", 1.1, 4.5, 0, 90), ("produce_stand", 1.1, 6.2, 0, 90), ("bread_rack", 11.75, 6.3, 0, -90),
                ("basket_stack", 7.2, .6, 0, 0), ("hanging_sign", 4.6, 6.4, 2.55, 0), ("hanging_sign", 8.5, 6.4, 2.55, 0),
                ("poster", 0, 2.6, 1.1, 90), ("clock", 6.8, 9.0, 2.3, 0), ("trash_bin", 2.9, .45, 0, 0)],
    "classroom": [("wall_map", 3.0, 7.0, 1.1, 0), ("poster", 5.0, 7.0, 1.1, 0), ("poster", 5.9, 7.0, 1.2, 0),
                  ("clock", 9.0, 6.1, 2.2, -90), ("bookshelf", .17, 3.6, 0, 90), ("coat_rack", 0, 4.9, 0, 90),
                  ("trash_bin", 8.6, 6.6, 0, 0), ("papers", 7.45, 5.1, .75, 90),
                  *[("desk_supplies", x, y, .75, -90) for x, y in ((2.4, 1.5), (2.4, 4.3), (3.9, 2.8), (3.9, 5.6),
                                                                  (5.4, 1.5), (5.4, 4.3))]],
    "waiting_room": [("clock", 4.0, 6.0, 2.3, 0), ("wall_map", 2.55, 6.0, 1.1, 0), ("poster", 0, 5.3, 1.1, 90),
                     ("poster", 8.0, .8, 1.1, -90), ("poster", 8.0, 3.0, 1.15, -90), ("trash_bin", .5, .45, 0, 0)],
    "student_home": [("rug", 3.3, 1.2, 0, 0), ("coat_rack", 0, 1.0, 0, 90), ("tableware", 1.3, 3.2, .755, 90),
                     ("bookshelf", 5.79, 3.9, 0, -90), ("floor_lamp", 5.65, 2.9, 0, 0), ("picture", 0, 2.9, 1.3, 90),
                     ("backsplash", 2.0, 4.95, 0, 0), ("bath_mat", 2.9, 6.75, 0, 0), ("rug", 7.6, 6.2, 0, 0),
                     ("nightstand", 8.5, 7.7, 0, 0), ("poster", 6.8, 4.45, 1.1, 180), ("desk_supplies", 7.5, 4.85, .75, 180),
                     ("nightstand", 9.7, 1.45, 0, -90), ("nightstand", 9.7, 3.75, 0, -90), ("rug", 7.6, 2.6, 0, 90),
                     ("picture", 8.5, 4.35, 1.3, 0)],
    "adult_flat": [("backsplash", 1.6, 6.5, 0, 0), ("rug", 3.2, 1.3, 0, 0), ("coat_rack", 0, 1.9, 0, 90),
                   ("tableware", 1.3, 4.3, .755, 0), ("bookshelf", .17, 3.0, 0, 90), ("floor_lamp", 4.7, 3.3, 0, 0),
                   ("picture", 0, 4.3, 1.35, 90), ("clock", 4.95, 3.3, 2.0, -90), ("nightstand", 5.85, 6.2, 0, 0),
                   ("rug", 6.6, 4.5, 0, 0), ("picture", 7.6, 3.25, 1.3, 180), ("bath_mat", 6.9, 1.2, 0, 0)],
    "workplace": [("whiteboard", 8.0, 2.4, 1.0, -90), ("bookshelf", 7.83, 5.3, 0, -90), ("printer_stand", 7.6, 1.3, 0, -90),
                  ("clock", 4.0, 6.0, 2.2, 0), ("coat_rack", 0, 1.4, 0, 90), ("trash_bin", 3.55, 2.4, 0, 0),
                  ("trash_bin", 6.35, 4.6, 0, 0), ("papers", 3.1, 2.4, .75, 0), ("papers", 4.9, 4.6, .75, 0),
                  ("tableware", .35, 3.6, .9, 90)],
    "garage": [("tool_panel", 0, 3.0, 1.1, 90), ("tool_cabinet", .3, 3.0, 0, 90), ("compressor", .3, 1.2, 0, 90),
               ("oil_drum", .4, 6.85, 0, 0), ("oil_drum", .4, 7.5, 0, 0), ("hose_reel", 10.0, 1.4, 1.2, -90),
               ("poster", 10.0, 4.5, 1.3, -90), ("clock", 6.2, 8.0, 2.7, 0), ("tool_cabinet", 6.5, 2.0, 0, -90),
               ("trash_bin", 7.4, .45, 0, 0)],
}
HOMES = ("student_home", "adult_flat")
NO_RADIATOR = ("grocery", "garage")

# Pohledy z výšky očí: místnost: {název: (pozice kamery, cíl)}. Kamery stojí na volné podlaze ≥ .3 m od stěn a nábytku (check_cameras.py).
EYE = {
    "grocery": {"vstup": ((1.0, .7, 1.65), (7.0, 6.5, 1.0)), "pokladna": ((11.2, 1.0, 1.65), (3.0, 6.0, 1.0))},
    "classroom": {"od_dveri": ((.5, .6, 1.65), (7.5, 5.2, 1.0)), "od_tabule": ((8.5, .8, 1.65), (2.0, 4.5, .9))},
    "waiting_room": {"od_vchodu": ((.9, .5, 1.65), (5.5, 5.5, 1.1)), "od_nastupiste": ((7.1, 5.5, 1.65), (2.0, 1.0, 1.0))},
    "student_home": {"obyvak": ((5.3, 1.0, 1.65), (1.2, 4.2, .9)), "pokoj": ((6.7, 5.5, 1.65), (9.4, 7.0, .8)),
                     "loznice": ((6.5, 3.9, 1.65), (9.4, 1.2, .8))},
    "adult_flat": {"obyvak": ((4.3, 5.3, 1.65), (1.0, 1.2, .9)), "loznice": ((5.45, 4.05, 1.65), (7.2, 6.2, .8))},
    "workplace": {"od_dveri": ((.6, .5, 1.65), (6.0, 4.6, .9))},
    "garage": {"od_vrat": ((8.6, .7, 1.7), (2.5, 6.0, 1.0)), "od_pracovniho_stolu": ((8.8, 7.0, 1.7), (1.5, 1.5, 1.0))},
}
# Opravené pohledy se vykreslují vodorovně (nulový náklon), aby se svislé hrany nábytku neklopily.
LEVEL_VIEWS = {("waiting_room", "od_vchodu"), ("waiting_room", "od_nastupiste"), ("student_home", "pokoj"),
               ("student_home", "loznice"), ("adult_flat", "obyvak"), ("adult_flat", "loznice")}
