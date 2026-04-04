#!/usr/bin/env python3
"""parse_amazon_v2.py — improved categorizer"""

import argparse, csv, json, sys
from collections import defaultdict
from pathlib import Path

def categorize(name: str) -> str:
    n = name.lower()

    # ── Vehicles ─────────────────────────────────────────────────────────────
    if any(k in n for k in ['3d print','filament','pla','abs','resin','fdm','ankermake','creality']): return '3D Printing'
    if any(k in n for k in ['aquarium','fish tank','fluval','aquaclear','seachem','fritz','substrate','rimless','aquatic','fish heater','flourite']): return 'Aquarium'
    if any(k in n for k in ['maverick','mud flap','bed liner','tonneau','tow hitch','wheel well','nz6z','window visor','floor mat ford','husky liner','egr 573']): return 'Vehicle – Maverick'
    if any(k in n for k in ['diode dynamics','stage series led','led pod','baja designs']): return 'Vehicle – Lighting'
    if any(k in n for k in ['polestar','fitcamx 4k dash cam compatible with polestar']): return 'Vehicle – Polestar'
    if any(k in n for k in ['tesla','model y','model 3']): return 'Vehicle – Tesla (family)'
    # Generic vehicle / auto accessories (older cars, general)
    if any(k in n for k in [
        'acura','rdx','honda civic','ford explorer','ford bronco','ford f-150',
        'ford fiesta','toyota pickup','lexus rx','axle bearing','wheel spacer',
        'locking hub','radius arm','tuxmat','weathertech','3d maxpider',
        'catalytic converter','oxygen sensor','shock absorb','strut prop',
        'wiper blade','headlight assembl','headlight clear','headlight restor',
        'paint protection film','scotchgard','car cover','windshield sun shade',
        'sunshade','sun visor','car floor mat','cargo liner','cargo cover',
        'hood trunk channel','antenna bypass','fm modulator','ipod interface',
        'iottie','car phone mount','car mount','air vent mount','cd slot',
        'obd','car fridge','12v fridge','fuse relay box','circuit breaker',
        'sound deadening','car audio','firestik','tire chain','tire repair',
        'tire inflator','air compressor pump','jump start','noco genius',
        'wheel lock','hitch cover','hitch plug','trimax','anti-rattle',
        'dent remover','suction cup puller','auto part','auto detail',
        'griot','carpr','cquartz','spraymax','car wash','meguiar','chemical guys',
        'detailing apron','water blade','glass polish','glass sealant',
        'sanding kit','paint prep','motor guard','run blocker',
        'k&n','air intake','performance air','kyb','mono-max','monoshock',
        'dorman','genuine honda','genuine ford','genuine acura','metra 99',
        'warn locking','rugged ridge','ditch light bracket','roof rack',
        'yakima','hov sticker','california hov',
    ]): return 'Vehicle – Other'

    # ── Outdoors / Kayak ──────────────────────────────────────────────────────
    if any(k in n for k in ['kayak','paddle','pfd','life vest','dry bag']): return 'Kayak / Outdoors'

    # ── Power / Camping ───────────────────────────────────────────────────────
    if any(k in n for k in ['ecoflow','jackery','power station','anker solix','portable power station','noco boost',
        'camping','sleeping pad','camp stove','camp cook','kelty','camp blanket','picnic','bestie blanket',
        'cooler','arctic zone','coleman airbed','portable grill','wolf and grizzly',
    ]): return 'Power / Camping'

    # ── EV / Scooter ─────────────────────────────────────────────────────────
    if any(k in n for k in ['scooter','ebike','electric scooter','segway','ninebot']): return 'EV / Scooter'

    # ── Gaming ────────────────────────────────────────────────────────────────
    if any(k in n for k in [
        'nintendo switch','playstation','xbox','game cartridge','ring fit',
        'mario','zelda','xenoblade','game builder','gaming headset',
        'nintendo 3ds','pokemon','animal crossing','super smash','mortal kombat',
        'sonic the hedgehog','fantasy life','exploding kittens','bears vs babies',
        'betrayal at house','board game','card game about kittens',
        'racing wheel','openwheeler','logitech g29','g920','wheel stand','seat lift kit',
        'kinect sensor','kinect adventures','lego star wars',
    ]): return 'Gaming'

    # ── Phone / Tablet Accessories ────────────────────────────────────────────
    if any(k in n for k in [
        'iphone case','ipad','airpod','magsafe','usb-c cable','lightning cable',
        'usb hub','anker powerline','anker 3-in-1',
        'otterbox','ballistic iphone','phone case','waterproof case iphone',
        'lightning digital av','airtag','tagvault',
    ]): return 'Phone / Tablet Accessories'

    # ── Camera / Photography ─────────────────────────────────────────────────
    if any(k in n for k in [
        'camera','lens','flash','speedlite','tripod','gimbal','osmo','gopro',
        'dashcam','dash cam','viofo','microsd','memory card',
        'panasonic lumix','canon eos','canon ef','olympus tg','nikon','reflector',
        'westcott','photo print','photo basics',
    ]): return 'Camera / Photography'

    # ── Electronics DIY ───────────────────────────────────────────────────────
    if any(k in n for k in [
        'raspberry pi','arduino','solder','electronic component','led strip','multimeter',
        'dc power supply','bench power','wanptek','anti-vandal led switch','led module',
        'oznium','18 gauge wire','18 awg','fermerry','silicone wire','stranded wire',
        'acrylic pipe','polycarbonate sheet','falken','micropipette','caliper',
        'electric arc lighter','tacklife','sugru moldable',
        'battery charger','la crosse','bc-900','eneloop','rechargeable',
        'kvm switch','iogear','usb kvm',
        'iphone battery repair','homsum li-ion',
    ]): return 'Electronics DIY'

    # ── Computer / Peripherals ────────────────────────────────────────────────
    if any(k in n for k in [
        'monitor','laptop','pc','gpu','cpu','ram','ssd','hard drive',
        'keyboard','mouse','headphone','speaker','microphone',
        'lenovo','router','tp-link','archer','modem','arris','surfboard',
        'soundbar','soundcore infini','echo plus','echo dot','alexa',
        'wacom','tablet pen','drawing tablet',
        'usb flash drive','sandisk dual drive',
    ]): return 'Computer / Peripherals'

    # ── Audio / Headphones ────────────────────────────────────────────────────
    if any(k in n for k in [
        'headphone','earphone','earbuds','earbud','in-ear','headset',
        'sennheiser','shure','status audio','anker soundcore','soundcore spirit',
        'v-moda','bluetooth receiver','samson bt','fm transmitter','roav',
        'anker powerconf','bluetooth speaker','g-boom',
        'howard leight','earmuff','hearing protect',
    ]): return 'Audio / Headphones'

    # ── Smart Home / Networking ───────────────────────────────────────────────
    if any(k in n for k in [
        'smart plug','smart bulb','eufy lumos','philips hue','wifi smart',
        'tp-link smart','outlet timer','mechanical timer','ge timer',
        'wake-up light','philips wake','sunrise alarm','airivo sunrise',
        'sleep light','dusk-to-dawn','led bulb','philips led','light bulb',
        'air purif','dehumidifier','eva-dry','edv-',
        'smoke alarm','carbon monoxide','first alert',
        'fan','vornado','lasko','air circulator','air mover','carpet dryer',
        'hvac','return air grille','duct cover',
        'smart home','hub required','wi-fi',
    ]): return 'Smart Home / Lighting'

    # ── Fitness / Exercise ────────────────────────────────────────────────────
    if any(k in n for k in [
        'fitness','exercise','workout','gym','dumbbell','barbell','weight',
        'pull up bar','chin up','dip bar','dip stand','push up',
        'foam roller','triggerpoint','massage gun','taotronics massage',
        'protein','mass gainer','bsn true-mass','optimum nutrition','supplement',
        'fitbit','activity wristband','heart rate monitor',
        'cycling jersey','pearl izumi','bike cargo rack','bike phone',
        'everlast boxing','badminton','yonex','racket',
    ]): return 'Fitness / Exercise'

    # ── Kitchen ───────────────────────────────────────────────────────────────
    if any(k in n for k in [
        'kitchen','cookware','pan','pot','knife','cutting board','coffee',
        'espresso','kettle','blender','dishwasher','cast iron','dutch oven',
        'lodge','oxo','pyrex','salad spinner','dish rack','food scale',
        'toaster','jar opener','tea infuser','tea ball','sourdough',
        'spiralizer','spiralize','cooking',
    ]): return 'Kitchen'

    # ── Tools ─────────────────────────────────────────────────────────────────
    if any(k in n for k in [
        'drill','saw','wrench','screwdriver','plier','hex key','torque','level',
        'tape measure','tool set','bench vise','yost bv','workbench',
        'powertec','ryobi','pressure washer','inflator','blower tool',
        'leatherman','multitool','pruner','ars hp',
        'dura block','sanding','creeper','omega creeper',
        'power probe','obd scanner',
    ]): return 'Tools'

    # ── Home Appliances ───────────────────────────────────────────────────────
    if any(k in n for k in [
        'vacuum','dyson','roomba','mop','broom','clean',
        'air purif','dehumidifier',
        'heating pad','sunbeam heating',
        'mattress protector','waterproof mattress','luna mattress',
        'bed pad','underpad','medline softnit',
        'wax warmer','candle warmer','candle melter',
    ]): return 'Home Appliances'

    # ── Furniture / Storage ───────────────────────────────────────────────────
    if any(k in n for k in [
        'desk','chair','shelf','storage','organiz','drawer','cabinet',
        'monitor mount','keyboard stand',
        'floor lamp','catalina lighting','lumbar','back support','seat cushion',
        'purple seat','perfect posture','duro-med','relax-a-bac',
        'furniture mover','slider furniture',
    ]): return 'Furniture / Storage'

    # ── Health / Personal Care ────────────────────────────────────────────────
    if any(k in n for k in [
        'supplement','vitamin','protein','health','medical','first aid','bandage','bidet',
        'nail clipper','clyppi','deodorant','harry\'s',
        'lip balm','lip cream','hand creme','library of flowers','parfum crema',
        'moisturizing glove','cotton gloves','dryer balls','sunseeke',
        'waterpik','water flosser','dental guard','denttek','teeth grinding',
        'neck pillow','travel pillow','trtl',
        'sleep mask','eye mask',
        'ant killer','terro','bug trap','zevo',
        'spa slipper','disposable slipper',
        'changing pad','munchkin',
    ]): return 'Health / Personal Care'

    # ── Clothing ─────────────────────────────────────────────────────────────
    if any(k in n for k in [
        'shirt','pants','jacket','hoodie','shorts','socks','shoes','boot',
        'hat','cap','belt','wallet','jeans','merino','smartwool','darn tough',
        'new balance','running shoe','sorel','slipper','sandal','spenco',
        'levi\'s','denim','fashion band','tungsten band','titanium band',
        'wedding band','carbon fiber band','ring',
    ]): return 'Clothing'

    # ── Books / Textbooks ─────────────────────────────────────────────────────
    if any(k in n for k in [
        'book','kindle',
        'operating system concepts','core java','human biology',
        'statistics for engineers','psychology','economics today',
        'points of view','challenge of democracy','introductory algebra',
        'foundations of algorithms','your college experience',
        'textbook','edition)',
    ]): return 'Books'

    # ── Musical Instruments ───────────────────────────────────────────────────
    if any(k in n for k in [
        'theremin','kalimba','guitar','ukulele','piano','keyboard instrument',
        'otamatone','melodica','pianica','yamaha p37d',
        'midi controller','midiplus','snark tuner','tuner',
        'badminton racket','yonex nanospeed',
        'fiberreed','reed','saxophone','clarinet',
        'fountain pen','lamy','rotring','pilot parallel','calligraphy pen',
        'mechanical pencil',
    ]): return 'Stationery / Instruments'

    # ── Office / Stationery ───────────────────────────────────────────────────
    if any(k in n for k in [
        'printer','brother','toner','ink cartridge','paper bag','baking sheet',
        'nordic ware','work apron','canvas apron',
        'clock','wall clock','atomic clock',
        'graphing calculator','ti-84',
        'drawing','art supply','photo print',
    ]): return 'Office / Stationery'

    # ── Gift Cards ────────────────────────────────────────────────────────────
    if any(k in n for k in ['gift card','gift certificate','reload','amazon smile shipping box']): return 'Gift Cards'

    # ── Baby ─────────────────────────────────────────────────────────────────
    if any(k in n for k in ['baby','diaper','infant','toddler','pacifier']): return 'Baby (gift)'

    # ── Gardening ────────────────────────────────────────────────────────────
    if any(k in n for k in ['plant','pot','soil','fertilizer','garden','seed','planter','lawn','pruner']): return 'Gardening'

    return 'Other'


def safe_float(v):
    try: return float(v)
    except: return 0.0


def sanitize_name(name: str) -> str:
    """Strip characters that break JS string literals when embedded in HTML."""
    name = name.replace('\ufeff', '')   # BOM — causes \\ufeff double-escape in JSON
    name = name.replace('`', "'")       # backtick — breaks template literal context
    return name


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('input_dir')
    parser.add_argument('--output', default='amazon_dashboard_data.json')
    parser.add_argument('--card', required=True, help='Last 4 digits of the statement card')
    args = parser.parse_args()

    base = Path(args.input_dir)
    orders_file = base / 'Your Amazon Orders' / 'Order History.csv'
    refunds_file = base / 'Your Returns & Refunds' / 'Refund Details.csv'

    with open(orders_file, encoding='utf-8-sig') as f:
        orders = list(csv.DictReader(f))

    refund_ids = set()
    if refunds_file.exists():
        with open(refunds_file, encoding='utf-8-sig') as f:
            refund_ids = {r['Order ID'] for r in csv.DictReader(f)}

    records = []
    for r in orders:
        date = r['Order Date'][:10]
        unit_price = safe_float(r['Unit Price'])
        qty = int(safe_float(r['Original Quantity']) or 1)
        records.append({
            'order_id':   r['Order ID'],
            'date':       date,
            'asin':       r['ASIN'],
            'product':    sanitize_name(r['Product Name']),
            'qty':        qty,
            'unit_price': unit_price,
            'total':      safe_float(r['Total Amount']),
            'card':       r['Payment Method Type'],
            'status':     r['Order Status'],
            'returned':   r['Order ID'] in refund_ids,
            'cat':        categorize(sanitize_name(r['Product Name'])),
        })

    def build_monthly(recs, filter_fn=None):
        by_month = defaultdict(lambda: {'total': 0, 'count': 0, 'cats': defaultdict(float)})
        for r in recs:
            if filter_fn and not filter_fn(r): continue
            key = r['date'][:7]
            spend = r['unit_price'] * r['qty']
            by_month[key]['total'] += spend
            by_month[key]['count'] += 1
            by_month[key]['cats'][r['cat']] += spend
        result = []
        for key in sorted(by_month):
            d = by_month[key]
            result.append({'stmt': key, 'total': round(d['total'], 2), 'txns': d['count'],
                           'cats': {k: round(v, 2) for k, v in sorted(d['cats'].items())}})
        return result

    all_monthly   = build_monthly(records)
    chase_monthly = build_monthly(records, lambda r: args.card in r['card'])

    by_product = defaultdict(lambda: {'total': 0, 'count': 0, 'cat': ''})
    for r in records:
        spend = r['unit_price'] * r['qty']
        by_product[r['product']]['total'] += spend
        by_product[r['product']]['count'] += 1
        by_product[r['product']]['cat'] = r['cat']
    top20 = [{'name': n, 'total': round(d['total'], 2), 'count': d['count'], 'cat': d['cat']}
             for n, d in sorted(by_product.items(), key=lambda x: -x[1]['total'])[:20]]

    grand_total = sum(r['unit_price'] * r['qty'] for r in records)

    output = {
        'all_monthly':    all_monthly,
        'chase_monthly':  chase_monthly,
        'top20_products': top20,
        'grand_total_all_cards': round(grand_total, 2),
        'total_orders':   len(records),
        'date_range':     f"{min(r['date'] for r in records)} to {max(r['date'] for r in records)}",
    }

    with open(args.output, 'w') as f:
        json.dump(output, f, indent=2)

    # Print category summary
    cat_totals = defaultdict(float)
    for r in records:
        cat_totals[r['cat']] += r['unit_price'] * r['qty']
    print(f"\nCategory breakdown ({len(records)} items, ${grand_total:,.2f} total):")
    for cat, total in sorted(cat_totals.items(), key=lambda x: -x[1]):
        pct = total / grand_total * 100
        print(f"  {cat:<35} ${total:>8,.2f}  ({pct:.1f}%)")
    print(f"\nOutput: {Path(args.output).resolve()}")

if __name__ == '__main__':
    main()
