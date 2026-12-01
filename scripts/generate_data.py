"""Generate the illustrative dataset for the TN PAL dashboard mockup.

Writes data/pal-data.js, which sets window.PAL_DATA. Everything here is fake:
school names, codes, enrolment, usage, faults and test scores are random draws
from a seeded generator, tuned so the state totals land near the targets and
figures used in the programme deck.

    python scripts/generate_data.py
"""
import json
import math
import random
from pathlib import Path

SEED = 2029
rng = random.Random(SEED)

YEARS = ["2027-28", "2028-29", "2029-30"]
SCORE_YEARS = ["2026-27"] + YEARS  # Feb assessments; 2026-27 is the pre-PAL baseline
MONTHS = ["Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec", "Jan", "Feb"]
TOTAL_SCHOOLS = 5000

# code, name, tile column, tile row, rollout phase, size weight, region
DISTRICTS = [
    ("TLR", "Tiruvallur", 6, 0, 1, 1.3, "North"), ("CHN", "Chennai", 7, 0, 1, 1.2, "Chennai metro"),
    ("VLR", "Vellore", 3, 1, 1, 1.1, "North"), ("RPT", "Ranipet", 4, 1, 3, 0.9, "North"),
    ("KPM", "Kancheepuram", 5, 1, 1, 1.0, "Chennai metro"), ("CGL", "Chengalpattu", 6, 1, 1, 1.1, "Chennai metro"),
    ("KGI", "Krishnagiri", 1, 2, 1, 1.4, "West"), ("TPT", "Tirupattur", 2, 2, 2, 0.9, "North"),
    ("TVM", "Tiruvannamalai", 4, 2, 1, 1.6, "North"), ("VPM", "Viluppuram", 5, 2, 1, 1.4, "North"),
    ("DPI", "Dharmapuri", 1, 3, 1, 1.2, "West"), ("SLM", "Salem", 2, 3, 1, 1.6, "West"),
    ("KKI", "Kallakurichi", 4, 3, 3, 1.1, "North"), ("CDL", "Cuddalore", 5, 3, 1, 1.4, "Delta"),
    ("NLG", "The Nilgiris", 0, 4, 2, 0.6, "West"), ("ERD", "Erode", 1, 4, 3, 1.2, "West"),
    ("NMK", "Namakkal", 2, 4, 3, 1.0, "West"), ("PBR", "Perambalur", 3, 4, 2, 0.6, "Delta"),
    ("ALR", "Ariyalur", 4, 4, 2, 0.6, "Delta"), ("MDT", "Mayiladuthurai", 5, 4, 2, 0.6, "Delta"),
    ("CBE", "Coimbatore", 0, 5, 1, 1.4, "West"), ("TUP", "Tiruppur", 1, 5, 2, 1.1, "West"),
    ("KRR", "Karur", 2, 5, 3, 0.7, "West"), ("TRY", "Tiruchirappalli", 3, 5, 2, 1.3, "Delta"),
    ("TNJ", "Thanjavur", 4, 5, 1, 1.3, "Delta"), ("TVR", "Tiruvarur", 5, 5, 2, 0.9, "Delta"),
    ("NGP", "Nagapattinam", 6, 5, 2, 0.6, "Delta"), ("DGL", "Dindigul", 2, 6, 3, 1.2, "South"),
    ("PDK", "Pudukkottai", 4, 6, 2, 1.2, "Delta"), ("THN", "Theni", 1, 7, 3, 0.8, "South"),
    ("MDU", "Madurai", 2, 7, 1, 1.4, "South"), ("SVG", "Sivaganga", 3, 7, 3, 0.9, "South"),
    ("TKS", "Tenkasi", 1, 8, 3, 0.9, "South"), ("VNR", "Virudhunagar", 2, 8, 2, 1.0, "South"),
    ("RMD", "Ramanathapuram", 3, 8, 2, 0.9, "South"), ("TNV", "Tirunelveli", 1, 9, 1, 1.0, "South"),
    ("TUT", "Thoothukudi", 2, 9, 2, 1.0, "South"), ("KKM", "Kanniyakumari", 1, 10, 2, 0.8, "South"),
]

# A few districts get real-sounding block lists; the rest are filled from the name generator.
KNOWN_BLOCKS = {
    "CHN": ["Tiruvottiyur", "Manali", "Madhavaram", "Tondiarpet", "Royapuram", "Thiru-Vi-Ka Nagar", "Ambattur",
            "Anna Nagar", "Teynampet", "Kodambakkam", "Valasaravakkam", "Alandur", "Adyar", "Perungudi", "Sholinganallur"],
    "CBE": ["Annur", "Karamadai", "Madukkarai", "Periyanaickenpalayam", "Pollachi North", "Pollachi South",
            "Sarcarsamakulam", "Sultanpet", "Sulur", "Thondamuthur", "Kinathukadavu", "Anaimalai"],
    "MDU": ["Alanganallur", "Chellampatti", "Kallikudi", "Kottampatti", "Madurai East", "Madurai West", "Melur",
            "Sedapatti", "Thirumangalam", "Thiruparankundram", "T. Kallupatti", "Usilampatti", "Vadipatti"],
    "NLG": ["Udhagamandalam", "Coonoor", "Kotagiri", "Gudalur"],
    "DPI": ["Dharmapuri", "Nallampalli", "Pennagaram", "Palacode", "Karimangalam", "Morappur", "Harur",
            "Pappireddipatti", "Kadathur", "Eriyur"],
    "TVM": ["Jawadhu Hills", "Polur", "Chengam", "Arni", "Kalasapakkam", "Vandavasi", "Cheyyar", "Thandarampattu",
            "Tiruvannamalai", "Kilpennathur", "Thurinjapuram", "Pudupalayam", "Anakkavur", "Chetpet",
            "Peranamallur", "Vembakkam", "West Arni", "Thellar"],
    "TLR": ["Ponneri", "Minjur", "Gummidipoondi", "Sholavaram", "Puzhal", "Villivakkam", "Poonamallee", "Tiruvallur",
            "Kadambathur", "Ellapuram", "Tiruttani", "Pallipattu", "R.K. Pet", "Poondi"],
    "RMD": ["Kadaladi", "Mudukulathur", "Kamuthi", "Paramakudi", "Bogalur", "Nainarkoil", "Thiruvadanai",
            "R.S. Mangalam", "Ramanathapuram", "Mandapam", "Tiruppullani"],
}
HILL_TRIBAL_BLOCKS = {"Jawadhu Hills", "Gudalur", "Kotagiri", "Udhagamandalam", "Coonoor", "Pennagaram", "Anaimalai"}

PRE = ["Puthu", "Keezha", "Mela", "Vada", "Then", "Periya", "Chinna", "Kila", "Nalla", "Thiru", "Kumara", "Rama",
       "Muthu", "Ponnu", "Sembu", "Vella", "Kalla", "Mara", "Panai", "Thenna", "Karu", "Siru", "Arasa", "Veera",
       "Mangala", "Sankara", "Kanda", "Selva", "Ilaya", "Kottai", "Ayya", "Vaigai", "Kaveri", "Malai", "Kurinji",
       "Mullai", "Neithal", "Marudha", "Alanga", "Pala", "Vilan", "Konga", "Athi", "Elumi", "Puli", "Mettu"]
SUF = ["palayam", "patti", "kulam", "nallur", "kottai", "puram", "ur", "kuppam", "thurai", "malai", "pettai",
       "pakkam", "nagar", "vadi", "gudi", "cheri", "kadu", "pudur", "samudram", "mangalam", "agaram", "thottam",
       "kurichi", "pallam", "konam", "vilai", "kurai", "medu", "mangadu", "vayal"]


def place():
    return rng.choice(PRE) + rng.choice(SUF)


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def g(sd=1.0):
    return rng.gauss(0, sd)


# ---------- schools per district ----------
wsum = sum(d[5] for d in DISTRICTS)
counts = [int(TOTAL_SCHOOLS * d[5] / wsum) for d in DISTRICTS]
i = 0
while sum(counts) < TOTAL_SCHOOLS:
    counts[i % len(counts)] += 1
    i += 1

# ---------- blocks (413 in all) ----------
TOTAL_BLOCKS = 413
bcounts = [max(4, round(TOTAL_BLOCKS * d[5] / wsum)) for d in DISTRICTS]
for di, d in enumerate(DISTRICTS):
    if d[0] in KNOWN_BLOCKS:
        bcounts[di] = len(KNOWN_BLOCKS[d[0]])
diff = TOTAL_BLOCKS - sum(bcounts)
order = [di for di, d in sorted(enumerate(DISTRICTS), key=lambda x: -x[1][5]) if d[0] not in KNOWN_BLOCKS]
k = 0
while diff != 0:
    di = order[k % len(order)]
    step = 1 if diff > 0 else -1
    if bcounts[di] + step >= 4:
        bcounts[di] += step
        diff -= step
    k += 1

blocks = []  # [name, districtIdx]
district_blocks = []
for di, d in enumerate(DISTRICTS):
    names = list(KNOWN_BLOCKS.get(d[0], []))
    used = set(names)
    if not names:
        names.append(d[1])  # most districts have a block named after the headquarters town
        used.add(d[1])
    while len(names) < bcounts[di]:
        n = place()
        if n not in used:
            used.add(n)
            names.append(n)
    ids = []
    for n in names:
        ids.append(len(blocks))
        blocks.append([n, di])
    district_blocks.append(ids)

# ---------- phases ----------
# Phase 3 districts (9) go live in 2029-30. 1,500 schools are phase 1 (2027-28),
# 2,000 phase 2 (2028-29) and 1,500 phase 3 (2029-30).
p3_district_total = sum(counts[di] for di, d in enumerate(DISTRICTS) if d[4] == 3)
p3_elsewhere = 1500 - p3_district_total
other = [di for di, d in enumerate(DISTRICTS) if d[4] != 3]
other_total = sum(counts[di] for di in other)
p1_total = sum(counts[di] for di, d in enumerate(DISTRICTS) if d[4] == 1)


def split(total, idxs, base):
    raw = {di: total * counts[di] / base for di in idxs}
    out = {di: int(v) for di, v in raw.items()}
    rest = total - sum(out.values())
    for di in sorted(idxs, key=lambda x: -(raw[x] - int(raw[x])))[:rest]:
        out[di] += 1
    return out


p3_quota = split(p3_elsewhere, other, other_total)
p1_idx = [di for di, d in enumerate(DISTRICTS) if d[4] == 1]
p1_quota = split(1500, p1_idx, p1_total)

# ---------- schools ----------
TYPES = ["Urban", "Rural", "Tribal", "Hill"]
CATS = ["PUMS", "GHS", "GHSS"]  # Panchayat Union Middle, Govt High, Govt Higher Secondary
schools = []  # name, blockIdx, udise, typeIdx, catIdx, phase, mathsTeachers
latent = []
dist_eff = [g(0.45) for _ in DISTRICTS]
for di, d in enumerate(DISTRICTS):
    n = counts[di]
    if d[4] == 3:
        phases = [3] * n
    else:
        p1 = p1_quota.get(di, 0)
        p3 = p3_quota.get(di, 0)
        phases = [1] * p1 + [3] * p3 + [2] * (n - p1 - p3)
        if d[4] == 2:
            phases = [2] * (n - p3) + [3] * p3
        rng.shuffle(phases)
    bids = district_blocks[di]
    used = set()
    for j in range(n):
        b = bids[j % len(bids)] if j < len(bids) else rng.choice(bids)
        bname = blocks[b][0]
        if d[0] == "CHN":
            t = 0
        elif bname in HILL_TRIBAL_BLOCKS or d[0] == "NLG":
            t = rng.choices([1, 2, 3], [0.3, 0.35, 0.35])[0]
        else:
            t = rng.choices([0, 1, 2], [0.16, 0.8, 0.04])[0]
        c = rng.choices([0, 1, 2], [0.42, 0.33, 0.25])[0]
        while True:
            nm = f"{CATS[c]} {place()}"
            if nm not in used:
                used.add(nm)
                break
        udise = f"33{di + 1:02d}{(b % 100):02d}{len(schools) % 100000:05d}"
        teachers = rng.choices([1, 2, 3, 4], [0.25, 0.4, 0.25, 0.1])[0]
        schools.append([nm, b, udise, t, c, phases[j], teachers])
        type_eff = [0.3, 0.0, -0.7, -0.5][t]
        latent.append(g(0.8) + dist_eff[di] + type_eff)

# ---------- yearly records ----------
RAMP_NEW = [0.55, 0.77, 0.86, 0.91, 0.93, 0.96, 0.88, 0.96, 1.0]
RAMP_OLD = [0.82, 0.9, 0.94, 0.96, 0.97, 0.98, 0.91, 0.97, 1.0]
FAULTS = ["Device not booting", "Broadband down", "Headphones damaged", "Power / UPS fault",
          "Software update failed", "Projector fault", "Keyboard or mouse fault"]
TICKET_STATUS = ["Open", "Assigned to vendor", "Awaiting parts"]

REC_COLS = ["s", "devT", "devW", "devReq", "e6", "e7", "e8", "ses6", "ses7", "ses8",
            "mM6", "mM7", "mM8", "aM6", "aM7", "aM8", "mT6", "mT7", "mT8", "aT6", "aT7", "aT8",
            "tchM", "tchT", "lastSess", "faults", "oldestFault", "loginFail",
            "t1", "t2", "t3", "t4", "t5", "t6", "t7", "t8", "t9"]

# enrolment and device stock are stable-ish across years
base_enrol = []
for si, s in enumerate(schools):
    t = s[3]
    lo, hi = [(55, 170), (22, 85), (12, 45), (14, 55)][t]
    base = rng.randint(lo, hi)
    base_enrol.append([max(8, int(base * f)) for f in (1.04 + g(0.05), 1.0, 0.95 + g(0.05))])

records = {}
tickets = {}
for yi, y in enumerate(YEARS):
    rows, trows = [], []
    for si, s in enumerate(schools):
        live_from = s[5] - 1
        if yi < live_from:
            continue
        yrs = yi - live_from
        q = latent[si] + [-0.55, 0.15, 0.45][yrs] + g(0.25)
        e = [max(6, int(v * (1 + g(0.04)))) for v in base_enrol[si]]
        req = max(6, math.ceil(max(e) / 4))
        devT = req + rng.choice([1, 2, 3, 3, 4, 5, 6, 8])
        faults = min(devT, max(0, int(rng.expovariate(1 / max(0.15, 0.55 - 0.25 * q)))))
        offline = 0
        if rng.random() < 0.045 + max(0, -q) * 0.04:
            offline = rng.randint(2, max(2, devT // 2))
        devW = max(0, devT - faults - offline)
        if offline and faults == 0:
            faults = offline
            devW = devT - faults
        oldest = (min(28, 1 + int(rng.expovariate(1 / 2.2))) if rng.random() > 0.06 else rng.randint(8, 28)) if faults else 0
        lab_ok = devW >= req

        ses_base = 84 + 6.5 * q + g(4) - (14 if not lab_ok else 0)
        ses = [clamp(round(ses_base + off + g(2.5)), 15, 100) for off in (2, 0, -3)]
        act_base = 79 + 6.5 * q + g(4) - (10 if not lab_ok else 0)
        aM = [clamp(round(act_base + off + g(3)), 10, 100) for off in (4, 0, -4)]
        aT = [clamp(round(a - 3 + g(3)), 8, 100) for a in aM]
        eff = clamp(1.0 + g(0.06), 0.8, 1.15)
        mM = [clamp(round(40 * ses[c] / 100 * aM[c] / 100 * eff * 10) / 10 + (0.8, 0, -0.6)[c], 2, 40) for c in range(3)]
        mT = [clamp(round((mM[c] * (aT[c] / max(1, aM[c])) * (0.97 + g(0.03))) * 10) / 10, 2, 40) for c in range(3)]

        tch = s[6]
        p_use = 1 / (1 + math.exp(-(1.0 + 0.9 * q)))
        tchM = sum(1 for _ in range(tch) if rng.random() < p_use)
        tchT = sum(1 for _ in range(tch) if rng.random() < p_use * 0.94)

        last = rng.randint(0, 5)
        if rng.random() < 0.035 + max(0, -q) * 0.05:
            last = rng.randint(14, 30)
            ses = [clamp(v - 15, 10, 100) for v in ses]
        login = rng.randint(3, 16) if rng.random() < 0.03 else 0

        avg = sum(mM[c] * e[c] for c in range(3)) / sum(e)
        ramp = RAMP_NEW if yrs == 0 else RAMP_OLD
        trend = [clamp(round(avg * r * (1 + g(0.025)) * 10), 5, 400) for r in ramp]
        trend[-1] = round(avg * 10)

        rows.append([si, devT, devW, req, *e, *ses, *[round(v * 10) for v in mM], *aM,
                     *[round(v * 10) for v in mT], *aT, tchM, tchT, last, faults, oldest, login, *trend])
        for f in range(faults):
            days = oldest if f == 0 else rng.randint(0, oldest)
            trows.append([si, rng.randrange(len(FAULTS)), days, rng.choices([0, 1, 2], [0.5, 0.35, 0.15])[0]])
    records[y] = rows
    tickets[y] = trows

# ---------- February assessments (all schools, PAL or not) ----------
scores = []
for si, s in enumerate(schools):
    live_from = s[5] - 1
    base_m = clamp(41 + 5 * latent[si] + g(3), 15, 80)
    base_t = clamp(48 + 4.5 * latent[si] + g(3), 18, 85)
    row = []
    for k, _ in enumerate(SCORE_YEARS):
        yi = k - 1
        yrs_live = max(0, yi - live_from + 1) if yi >= 0 else 0
        drift = 0.6 * k
        row.append(round(clamp(base_m + drift + 2.6 * yrs_live + g(1.8), 10, 95)))
        row.append(round(clamp(base_t + drift + 1.8 * yrs_live + g(1.8), 10, 95)))
    scores.append(row)

data = {
    "meta": {
        "note": "Illustrative data generated by scripts/generate_data.py. Not real schools or results.",
        "seed": SEED, "years": YEARS, "scoreYears": SCORE_YEARS, "months": MONTHS,
        "types": TYPES, "cats": CATS, "faultTypes": FAULTS, "ticketStatus": TICKET_STATUS,
        "recCols": REC_COLS,
    },
    "districts": [list(d[:5]) + [d[6]] for d in DISTRICTS],
    "blocks": blocks,
    "schools": schools,
    "records": records,
    "tickets": tickets,
    "scores": scores,
}

out = Path(__file__).resolve().parent.parent / "data" / "pal-data.js"
out.parent.mkdir(exist_ok=True)
out.write_text("window.PAL_DATA=" + json.dumps(data, separators=(",", ":")) + ";\n", encoding="utf-8")

# quick summary so the numbers can be sanity-checked against the deck
for y in YEARS:
    rs = records[y]
    C = {c: i for i, c in enumerate(REC_COLS)}
    E = lambda r: r[C["e6"]] + r[C["e7"]] + r[C["e8"]]
    tot = sum(E(r) for r in rs)
    wavg = lambda keys: sum(sum(r[C[k]] * r[C["e" + k[-1]]] for k in keys) for r in rs) / tot
    lab = sum(1 for r in rs if r[C["devW"]] >= r[C["devReq"]]) / len(rs) * 100
    tchn = sum(schools[r[0]][6] for r in rs)
    print(f"{y}: schools={len(rs)} districts={len({blocks[schools[r[0]][1]][1] for r in rs})} "
          f"lab={lab:.0f}% ses={wavg(['ses6','ses7','ses8']):.0f}% act={wavg(['aM6','aM7','aM8']):.0f}% "
          f"min={wavg(['mM6','mM7','mM8'])/10:.1f} tch={sum(r[C['tchM']] for r in rs)/tchn*100:.0f}% "
          f"nosess={sum(1 for r in rs if r[C['lastSess']]>=14)} labsBelow={sum(1 for r in rs if r[C['devW']]<r[C['devReq']])} "
          f"faults7={sum(1 for r in rs if r[C['oldestFault']]>7)} tickets={len(tickets[y])}")
print("blocks", len(blocks), "schools", len(schools), "size KB", out.stat().st_size // 1024)
