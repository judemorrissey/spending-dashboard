#!/usr/bin/env python3
"""
parse_statements.py
Parse Chase Amazon Visa PDF statements into a CSV.

Usage:
  python3 parse_statements.py <statements-dir> [--output <file.csv>]

Output columns: date, stmt_year, stmt_month, category, desc, amount
"""

import argparse
import csv
import os
import re
import sys
from pathlib import Path

import pdfplumber

# ── Category rules ────────────────────────────────────────────────────────────
# Evaluated in order; first match wins.

CATEGORY_RULES = [
    # Payments / credits — excluded from output entirely
    ("_SKIP", [
        r"payment thank you",
        r"autopay payment",
        r"online payment",
        r"returned payment",
        r"^payment ",
    ]),

    # Amazon
    ("Amazon", [
        r"amzn mktp",
        r"amazon mktpl",
        r"amazon\.com\*",
        r"amazon prime\*",
        r"amazon digital",
        r"kindle",
        r"^amazon\.com ",
        r"^amz\*",
    ]),

    # Gas
    ("Gas", [
        r"chevron",
        r"shell ",
        r"arco ",
        r"76 ",
        r"exxon",
        r"mobil",
        r"valero",
        r"circle k",
        r"polestar",
        r"total \d",  # TOTAL 522 PCG (Philippines gas)
        r"^gas ",
    ]),

    # EV Charging
    ("EV Charging", [
        r"ev.?go",
        r"electrify america",
        r"blink charging",
        r"tesla supercharg",
        r"chargepoint",
        r"volta charging",
        r"evcs ",
        r"clippercreek",
    ]),

    # Groceries
    ("Groceries", [
        r"sprouts farmers",
        r"safeway",
        r"trader joe",
        r"whole foods",
        r"costco whse",
        r"mitsuwa",
        r"seafood city",
        r"99 ranch",
        r"h mart",
        r"smart & final",
        r"savemore",
        r"puregold",
        r"robinsons supermar",
        r"sm supermarket",
        r"rays food place",
    ]),

    # Target
    ("Target", [
        r"\btarget\b",
    ]),

    # Dining – Fast Food
    ("Dining – Fast Food", [
        r"jollibee",
        r"chowking",
        r"mcdonald",
        r"in n out",
        r"in-n-out",
        r"jack in the box",
        r"taco bell",
        r"burger king",
        r"wendy",
        r"popeyes",
        r"kfc ",
        r"panda express",
        r"chipotle",
        r"subway ",
        r"five guys",
        r"shake shack",
        r"habit ",
        r"starbird",
        r"rubio",
        r"del taco",
        r"carl's jr",
        r"sonic ",
        r"pizza hut",
        r"domino",
        r"little caesar",
        r"papa john",
        r"wingstop",
        r"raising cane",
        r"chick-fil-a",
        r"onigilly",
    ]),

    # Dining – Cafes / Boba / Bakeries
    ("Dining – Cafes / Boba / Bakeries", [
        r"starbucks",
        r"peet'?s coffee",
        r"\bboba\b",
        r"rabbit rabbit tea",
        r"tiger tea",
        r"yifang",
        r"valerio",
        r"sheng kee",
        r"clover bakery",
        r"satura",
        r"paris baguette",
        r"85c bakery",
        r"beard papa",
        r"matcha cafe",
        r"river tea",
        r"udon.*stone",
        r"par udon",
        r"kape republik",
        r"bagel street",
        r"bakery",
        r"patisserie",
        r"\bcafe\b",
        r"\bboba\b",
        r"milk tea",
        r"tea house",
        r"snack\*",
    ]),

    # Dining – Restaurants
    ("Dining – Restaurants", [
        r"majikku ramen",
        r"catelli",
        r"aji ichi",
        r"pacifica thai",
        r"curry life",
        r"tomatina",
        r"kabuki",
        r"bayhill vietnamese",
        r"qbb ",
        r"mr banh mi",
        r"sq \*",           # Square reader (restaurants)
        r"tst\*",           # Toast POS (restaurants)
        r"samgyup",
        r"banana leaf",
        r"din tai fung",
        r"johns pizza",
        r"coup de thai",
        r"nick the greek",
        r"guerrero",
        r"cilantro",
        r"egg happiness",
        r"la mexicana",
        r"aristocrat restaurant",
        r"yabu ",
        r"mama lou",
        r"cafe mary grace",
        r"mann hann",
        r"ghl\*",
        r"restaurant",
        r"bistro",
        r"ramen",
        r"sushi",
        r"thai ",
        r"pho ",
        r"pizza",
        r"shakeys",
        r"imono ",
        r"chibog",
        r"curry hyuga",
        r"la espuela",
        r"marugame",
        r"tacos y tortas",
        r"mom.?s tofu",
        r"le quy",
        r"tsing tao",
    ]),

    # Groceries (Philippine)
    ("Groceries", [
        r"sm store",
        r"sm hypermarket",
    ]),

    # Philippines / Remittance
    ("Philippines / Remittance", [
        r"ikea pasay",
        r"true value cloverleaf",
        r"nine west rockwell",
        r"sm store",
        r"irvins salted egg",
        r"mumuso",
        r"watsons ",
        r"octagon computer",
        r"uniqlo rob",
        r"ace hardware sm",
        r"mekeni",
        r"island pacific",
        r"miniso depot",
        r"soup shop cerritos",
        r"abenson",
        r"handyman",
        r"mr diy",
        r"nbs uptown",
        r"office warehouse",
        r"kultura sm",
        r"bubu taguig",
        r"globe-esim",
        r"imono malabon",  # catch-all for PH if not already matched
    ]),

    # Travel / Parking
    ("Travel / Parking", [
        r"hotel",
        r"sheraton",
        r"cosmopolitan hotel",
        r"marriott",
        r"hilton",
        r"hyatt",
        r"airbnb",
        r"vrbo",
        r"expedia",
        r"united air",
        r"southwest air",
        r"delta air",
        r"alaska air",
        r"spirit air",
        r"frontier air",
        r"parking",
        r"clipper card",
        r"caltrain",
        r"bart ",
        r"lyft",
        r"uber trip",
        r"oojo travel",
        r"koa",
        r"rim village",
        r"kampgrounds",
        r"campground",
        r"koa ",
        r"koa\.",
        r" inn ",
        r" inn$",
        r"inn at ",
        r" lodge",
        r" resort",
        r"state park",
        r"redwoods state",
        r"aspen inn",
    ]),

    # Rideshare
    ("Rideshare", [
        r"^lyft ",
        r"^uber ",
    ]),

    # Auto / Hardware
    ("Auto / Hardware", [
        r"plumbing",
        r"home depot",
        r"lowes",
        r"ace hardware",
        r"oreilly auto",
        r"autozone",
        r"napa auto",
        r"pep boys",
        r"oil changer",
        r"firestone",
        r"jiffy lube",
        r"caliber collision",
        r"geico",
        r"state farm",
        r"dmv ",
        r"great clips",
        r"car wash",
        r"carwash",
        r"winston.*auto",
        r"acura of",
        r"serramonte ford",
        r"pacific manor hardware",
        r"homewarranty",
        r"home warranty",
        r"o'reilly",
    ]),

    # Outdoor / Gear / Auto Accessories
    ("Outdoor / Gear / Auto Accessories", [
        r"\brei\b",
        r"rei\.com",
        r"diode dynamics",
        r"tuxmat",
        r"patagonia",
        r"the north face",
        r"columbia sport",
        r"backcountry",
        r"moosejaw",
        r"bass pro",
        r"cabela",
        r"4wheel parts",
        r"quadratec",
        r"crutchfield",
        r"orukayak",
        r"stealth hitches",
        r"huckberry",
        r"dicks sporting",
        r"kayak connection",
        r"tufskinz",
        r"xpel,",
        r"dahon\.com",
    ]),

    # Electronics
    ("Electronics", [
        r"best buy",
        r"bestbuy",
        r"video only",
        r"1up usa",
        r"apple\.com",
        r"apple store",
        r"microcenter",
        r"newegg",
        r"b&h photo",
        r"adorama",
        r"lg electronics",
        r"samsung",
        r"jetpens",
        r"octagon computer",
    ]),

    # Entertainment / Games
    ("Entertainment / Games", [
        r"steam",
        r"playstation",
        r"nintendo",
        r"xbox",
        r"blizzard",
        r"twitch",
        r"humble bundle",
        r"gamestop",
        r"fandango",
        r"amc ",
        r"regal ",
        r"cinemark",
    ]),

    # Clothing / Fashion
    ("Clothing / Fashion", [
        r"uniqlo",
        r"h&m ",
        r"zara ",
        r"nordstrom",
        r"macys",
        r"gap ",
        r"old navy",
        r"banana republic",
        r"marshalls",
        r"tj maxx",
        r"ross stores",
        r"forever 21",
        r"nine west",
        r"nike ",
        r"adidas",
        r"vans ",
        r"aldo ",
        r"foot locker",
        r"new balance",
        r"express#",
        r"express #",
        r"premium outlets",
    ]),

    # Pets / Aquarium
    ("Pets / Aquarium", [
        r"aquarium",
        r"aquariumcoop",
        r"petco",
        r"petsmart",
        r"chewy",
        r"pet supplies",
        r"blooming aquatics",
    ]),

    # Health / Medical
    ("Health / Medical", [
        r"kaiser",
        r"cvs pharmacy",
        r"walgreens",
        r"rite aid",
        r"xp health",
        r"pharmacy",
        r"medical",
        r"dental",
        r"optometry",
        r"urgent care",
        r"hospital",
        r"optical illusions",
        r"warby parker",
        r"kiehl",
        r"xphealth",
        r"usps",  # close enough
    ]),

    # Home / Decor
    ("Home / Decor", [
        r"ikea east",
        r"ikea ",
        r"west elm",
        r"pottery barn",
        r"crate & barrel",
        r"williams sonoma",
        r"plant and pottery",
        r"wayfair",
        r"bed bath",
        r"tuesday morning",
        r"world market",
        r"brooklinen",
        r"smithey",
        r"therapy stores",
        r"crateandbarrel",
        r"zwilling",
        r"delonghi",
    ]),

    # Subscriptions / Misc Services
    ("Subscriptions / Misc Services", [
        r"h&r block",
        r"hrblock",
        r"h and r block",
        r"home warranty",
        r"amazon prime",
        r"prime video",
        r"netflix",
        r"spotify",
        r"apple music",
        r"hulu",
        r"disney\+",
        r"hbo",
        r"wikipedia",
        r"wikimedia",
        r"dropbox",
        r"google storage",
        r"microsoft 365",
        r"office 365",
        r"adobe",
        r"chatgpt",
        r"openai",
        r"anthropic",
        r"home guard",
        r"digital tax solutions",
        r"block live",
        r"hrb online",
        r"tax product",
    ]),

    # Office Supplies
    ("Office Supplies", [
        r"office depot",
        r"staples",
        r"officeworks",
        r"maido stationery",
    ]),
]

# Compile regexes once
COMPILED_RULES = [
    (cat, [re.compile(p, re.IGNORECASE) for p in patterns])
    for cat, patterns in CATEGORY_RULES
]


def categorize(desc: str) -> str:
    for cat, patterns in COMPILED_RULES:
        for pat in patterns:
            if pat.search(desc):
                return cat
    return "Misc / Other"



# ── Transaction overrides ─────────────────────────────────────────────────────
# Keyed by transaction date (YYYY/MM/DD). Fires before auto-categorization.
# Use when a specific transaction is miscategorized by the general rules.
# The note is for human reference only — explains why the override exists.
# Format: 'YYYY/MM/DD': ('Category', 'note explaining the override')
# If multiple transactions on the same date need overrides, use the desc
# as a tiebreaker by keying on 'YYYY/MM/DD|partial_desc'.
OVERRIDES = {
}

def categorize_with_overrides(date: str, desc: str) -> str:
    """Check OVERRIDES first, fall back to pattern matching."""
    if date in OVERRIDES:
        return OVERRIDES[date][0]
    # Also check date|desc prefix for same-day disambiguation
    for key, (cat, _) in OVERRIDES.items():
        if '|' in key:
            d, desc_hint = key.split('|', 1)
            if d == date and desc_hint.lower() in desc.lower():
                return cat
    return categorize(desc)

# ── Parsing ───────────────────────────────────────────────────────────────────

# Matches a transaction line: MM/DD  DESCRIPTION  AMOUNT
TXN_RE = re.compile(r'^(\d{2}/\d{2})\s+(.+?)\s+(-?[\d,]+\.\d{2})$')

# Matches an order number line following an Amazon transaction
ORDER_RE = re.compile(r'order number\s+([\d-]+)', re.IGNORECASE)

# Lines to skip (not transactions)
SKIP_LINE_RE = re.compile(
    # r'order number|'  # removed — order numbers are now captured as join keys for Amazon data
    r'philippine peso|'
    r'exchg rate|'
    r'split transaction|'
    r'^\s*x\s*$|'
    r'page\s*\d+\s*of\s*\d+|'
    r'statement date|'
    r'^\d{7}\s+fis',
    re.IGNORECASE
)

# Section boundaries
POINTS_SECTION_RE = re.compile(r'shop with points|PURCHASES AND REDEMPTIONS', re.IGNORECASE)
ACTIVITY_SECTION_RE = re.compile(r'account activity', re.IGNORECASE)
INTEREST_SECTION_RE = re.compile(r'interest charges|year.to.date totals', re.IGNORECASE)
PAYMENTS_SECTION_RE = re.compile(r'^payments and other credits', re.IGNORECASE)
PURCHASE_SECTION_RE = re.compile(r'^purchase$', re.IGNORECASE)


def parse_statement(pdf_path: Path) -> list[dict]:
    """Parse a single statement PDF and return a list of transaction dicts."""
    # Extract stmt_year and stmt_month from filename: YYYYMMDD-...
    fname = pdf_path.stem  # e.g. 20240602-statements-0000-
    stmt_year = int(fname[:4])
    stmt_month = int(fname[4:6])

    transactions = []

    with pdfplumber.open(pdf_path) as pdf:
        in_points = False
        in_interest = False
        in_payments = False

        for page in pdf.pages:
            text = page.extract_text() or ""
            lines = text.splitlines()

            for line in lines:
                line = line.strip()
                if not line:
                    continue

                # Section detection
                if POINTS_SECTION_RE.search(line):
                    in_points = True
                    continue
                if INTEREST_SECTION_RE.search(line):
                    in_interest = True
                    continue
                if PAYMENTS_SECTION_RE.match(line):
                    in_payments = True
                    continue
                if PURCHASE_SECTION_RE.match(line):
                    in_payments = False
                    continue

                if in_points or in_interest:
                    continue

                # Capture order number and attach to most recent transaction
                order_m = ORDER_RE.match(line)
                if order_m and transactions:
                    transactions[-1]["order_id"] = order_m.group(1)
                    continue

                if SKIP_LINE_RE.search(line):
                    continue

                m = TXN_RE.match(line)
                if not m:
                    continue

                mmdd, desc, amount_str = m.group(1), m.group(2).strip(), m.group(3)
                amount = float(amount_str.replace(',', ''))

                # Skip payments/credits
                if in_payments or amount < 0:
                    continue

                # Infer transaction year
                txn_month = int(mmdd[:2])
                if txn_month > stmt_month + 1:
                    # Transaction is from prior year (e.g. Dec txn in Jan statement)
                    txn_year = stmt_year - 1
                else:
                    txn_year = stmt_year

                txn_date = f"{txn_year}/{mmdd[:2]}/{mmdd[3:]}"

                cat = categorize_with_overrides(txn_date, desc)
                if cat == "_SKIP":
                    continue

                transactions.append({
                    "date": txn_date,
                    "stmt_year": stmt_year,
                    "stmt_month": stmt_month,
                    "category": cat,
                    "desc": desc,
                    "amount": f"{amount:.2f}",
                    "order_id": "",  # populated by next line if Amazon order
                })

    return transactions


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description='Parse Chase statement PDFs to CSV.')
    parser.add_argument('input_dir', help='Folder containing PDF statements')
    parser.add_argument('--output', default='cc_transactions.csv', help='Output CSV path')
    args = parser.parse_args()

    input_dir = Path(args.input_dir)
    if not input_dir.is_dir():
        print(f'Error: "{input_dir}" is not a valid directory', file=sys.stderr)
        sys.exit(1)

    # Skip duplicate -1 files
    pdf_files = sorted([
        f for f in input_dir.glob('*.pdf')
        if not f.stem.endswith('-1')
    ])

    if not pdf_files:
        print('No PDF files found.')
        return

    print(f'Parsing {len(pdf_files)} statements...\n')

    all_txns = []
    errors = 0

    for pdf_path in pdf_files:
        try:
            txns = parse_statement(pdf_path)
            print(f'  {pdf_path.name}: {len(txns)} transactions')
            all_txns.extend(txns)
        except Exception as e:
            print(f'  ERROR {pdf_path.name}: {e}')
            errors += 1

    # Write CSV
    output_path = Path(args.output)
    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['date', 'stmt_year', 'stmt_month', 'category', 'desc', 'amount', 'order_id'])
        writer.writeheader()
        writer.writerows(all_txns)

    print(f'\nDone. {len(all_txns)} transactions across {len(pdf_files) - errors} files.')
    print(f'Output: {output_path.resolve()}')


if __name__ == '__main__':
    main()
