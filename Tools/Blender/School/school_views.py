"""Viewpoints in metres east/south relative to the project origin. Lens in mm."""
SHOTS={
    'Branka':((688.16,1108.85,7.85),(699.6,1121.8,7.98),18,'Škola od Revoluční','Původní řady oken vystřídala světlá stěna haly. Branka, sloup a pěší cesta navazují na živý plot.'),
    'Telocvicna':((729.54,1105.90,4.27),(716.02,1119.25,7.14),23,'Žlutá stěna tělocvičny','Od parkovacích míst jsou vidět žluté panely, horní pás prosklení a tmavé ostění.'),
    'Krizovatka':((711.87,1089.46,6.12),(727,1112,5.44),21,'Začátek Pivovarské','Pohled do svažité ulice, k boční stěně haly a směrem k rybníku.'),
    'Chodnik':((692.38,1116.12,7.43),(707.37,1146.68,6.53),24,'Od branky k budově C','Cesta podél modré fasády. Část dvora a vstup do budovy jsou odhadnuté.'),
    'Kridlo':((754,1120,2.45),(734,1136,6),22,'Křídlo u parkoviště','Nižší členěná přístavba s průběžnými okny v místě původního žlutého pole.'),
    'Strechy':((752,1065,63),(705,1136,5.5),39,'Rozdělení střech','Rozdílné výšky haly a přístavby, původní západní křídlo a pole fotovoltaiky podle ortofota. Počty panelů jsou přibližné.')
}
if __name__=='__main__':
    import sys
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Centre'))
    from render_centre import run
    run(SHOTS,'School')
