"""Offline gallery for the two successive pairs of release builds."""
import sys,json,base64
from pathlib import Path
from shots import views

def photo(directory,key):
    return 'data:image/jpeg;base64,'+base64.b64encode((Path('docs')/directory/(key+'.jpg')).read_bytes()).decode()

def pair(key,version,title,left,right):
    return [title,version,photo(left,key),photo(right,key)]

items=[pair(k,3,v[0],'v093/pred','v093/po') for k,v in views.items()]
for k,title in [('partyzanska','Partyzánská'),('garaz','Garáž'),('kratka','Krátká'),('dvojdum','Ke Skále'),('brezova','Březová'),('blok','Pohled shora')]:
    items.append(pair(k,2,title,'v091/ulice','v092/ulice'))
Path(sys.argv[1]).write_text(Path(__file__).with_name('gallery.html').read_text().replace('/*DATA*/',json.dumps(items,ensure_ascii=False)))
