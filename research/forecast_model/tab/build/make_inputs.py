import json, sys
sys.path.insert(0, '.')
from sites2 import S
from opmap import OPM, SRC
W = './'  # folder holding orig/assumptions.json, orig/dps.json; ev.json and rs.json are Supabase reads of the cited ids
A = json.load(open(W + 'orig/assumptions.json')); D = json.load(open(W + 'orig/dps.json'))
ev = {x['id']: x for x in json.load(open('ev.json'))}; tk = {x['id']: x['ticker'] for x in json.load(open('rs.json'))}
AS_OF = '2026-12-22'
# ---------------- sites.json
ALLOW_ST = {'TX': [0.8, 0.5], 'VA': [1.6, 1.6], 'GA': [1.0, 1.0], 'AZ': [0.9, 0.9], 'OH': [0.6, 0.5], 'IN': [0.4, 0.4], 'PA': [0.3, 0.3],
            'MS': [0.2, 0.2], 'OK': [0.1, 0.1], 'TN': [0.3, 0.1], 'Other': [5.0, 5.2]}
ALLOW_OP = {'Amazon': [2.3, 2.4], 'Google': [1.4, 1.3], 'Microsoft': [1.9, 1.5], 'Meta': [1.5, 1.8], 'Oracle': [0.6, 0.5], 'SpaceX': [0.6, 0.5],
            'CoreWeave': [0.25, 0.3], 'Stargate': [0, 0.2], 'Crusoe': [0.15, 0.2], 'Lambda': [0.25, 0.35], 'IREN': [0, 0.1], 'Nscale': [0, 0.05],
            'Nebius': [0.25, 0.25], 'Rest': [2.0, 1.35]}
for i in range(2):
    a, b = sum(v[i] for v in ALLOW_ST.values()), sum(v[i] for v in ALLOW_OP.values())
    assert abs(a - b) < 1e-6, (i, a, b)
sites = []
for s in S:
    st, name, user, mw, basis, a7, a8, why = s
    sites.append(dict(st=st, site=name, user=user, mw=mw, basis=basis, add={'2027': a7, '2028': a8},
                      ops=OPM.get(name, {'Rest': 1}), why=why, src=SRC.get(name, [])))
SJ = dict(as_of=AS_OF, unit='MW of critical IT energized in the year', periods=['2027', '2028'],
          note="Site-by-site schedule (Claude, Dec 21-22): each tracker site over ~100 MW gets an IT-MW add for 2027 and 2028 from its permits, power and financing, with ERCOT gating applied in Texas. Existing-campus allowance covers expansions at operating hyperscaler campuses the tracker does not list.",
          sites=sites,
          allowance=dict(by_state={k: {'2027': v[0], '2028': v[1]} for k, v in ALLOW_ST.items()},
                         by_op={k: {'2027': v[0], '2028': v[1]} for k, v in ALLOW_OP.items()},
                         why="Expansions at operating campuses not in the tracker (Northern Virginia, Atlanta, Phoenix, Columbus, Memphis and hyperscaler campuses in OR, IA, NE, UT, NV, WA, SC, NC). 'Other' is spread over states by the tracker pipeline mix.",
                         src=[70357, 71539]),
          gating=dict(why="Texas: ERCOT has paused energizing new loads of 75 MW or more since Aug 3, 2026; base-load sites confirmed Dec 17-18 can proceed, studied-load allocations slip to Oct 8, 2027 and transmission approvals to Apr 2028; TCEQ permits frozen since Sep 21; ERCOT short of reserve margin in 2028.",
                      src=[71350, 72361, 72367, 71912, 71808, 71659, 71539, 67418]))
json.dump(SJ, open(W + 'sites.json', 'w'), indent=1)
# tracked by operator
trk = {o: [0, 0] for o in A['operators']}
for x in sites:
    for o, w in x['ops'].items():
        trk[o][0] += x['add']['2027'] * w / 1000; trk[o][1] += x['add']['2028'] * w / 1000
US_NEW = {o: [round(trk[o][i] + ALLOW_OP[o][i], 3) for i in range(2)] for o in A['operators']}
print('US new', {o: v for o, v in US_NEW.items()}, [round(sum(v[i] for v in US_NEW.values()), 2) for i in range(2)])
# ---------------- capex
CX = {  # 2027, 2028, 2029, why, src, conf
 'Amazon': (320, 370, 385, "Bottom-up: ~6.4 GW of AI IT adds in 2027 and ~7.2 GW in 2028 at $41-43bn/GW (TD Cowen ~$42bn/GW, memory inflation) plus ~$58-60bn of non-AI capex. Key datapoint: Jassy will spend 'meaningfully more' in both 2027 and 2028, with 2027 capacity 'largely' sold out. Trainium unit cuts (2.0-2.5M in 2027) keep me from going higher. Funded by AA bonds.",
            [70508, 62035, 71127, 64142, 72498, 72395, 61325], 'med'),
 'Microsoft': (190, 234, 250, "Bottom-up: ~4.0 / 4.5 GW of AI adds at $46-48bn/GW (NVIDIA-heavy) plus ~$41-44bn other = $225bn / $260bn including finance leases; on FactSet's cash basis that is ~$190bn / $234bn (same gap to consensus). Key datapoint: calendar-2026 capex cut to ~$170bn as third-party capacity slipped into 2H, and Microsoft has capped neocloud contracting. Self-funded.",
               [64059, 62456, 67203, 61077, 62447], 'med'),
 'Google': (320, 385, 395, "Bottom-up: ~5.4 / 6.5 GW at $43-45bn/GW (TPU-heavy) plus ~$88-92bn other (servers for Search and YouTube, TPU systems sold to third parties). Key datapoint: Alphabet 'expects capex to increase significantly in 2027'; Morgan Stanley has compute 11.1 -> 20.2 -> 31.6 GW at YE26-28. Kuo's ~1M-unit TPU 8i cut trims 2027. Funded by AA+ bonds.",
            [38626, 72290, 70047, 63479, 69527, 64236], 'med'),
 'Meta': (230, 255, 275, "Bottom-up: ~4.6 / 4.9 GW at $42-44bn/GW plus ~$42-44bn other, less ~1% for finance-lease principal (FactSet cash basis). Key datapoint: Meta says it met its 2026 goal of 2.1 GW and is building 2027 capacity; Hyperion only adds from 2028, so Prometheus, El Paso, Tulsa, Becker and Delta Forge carry 2027. Risk: SemiAnalysis cut Meta's 2028 net-new GW 35%. IG bonds plus off-balance-sheet JVs.",
          [72452, 65541, 70847, 71178, 71682, 72218], 'med'),
 'Oracle': (94, 80, 60, "Fiscal guidance calendarized (CY = 5/12 FY(t) + 7/12 FY(t+1)): FY27 $92.5bn, FY28 ~$95bn peak, FY29 ~$70bn -> $94bn / $80bn. Key datapoint: FY27 capex $90-95bn reaffirmed Dec 14 (~$70bn net cash) and peak capex in FY27-28, stepping down in FY29. Customer-provided hardware sits under Stargate. IG/BBB bonds, prepayments, vendor finance.",
            [71976, 65530, 69745, 71965, 67348, 72352], 'med'),
 'SpaceX': (220, 215, 225, "Bottom-up: ~4.5 GW of AI compute bought in 2027 at ~$43bn/GW plus ~$26bn of SpaceX non-AI capex; 2028 ~4.0 GW at $45bn plus $35bn. Key datapoint: Musk targets +10 GW in 2027, but that needs ~8 GW at sites not yet permitted; SemiAnalysis cut Starbase 2027 to 700 MW on its 780 MW permit. Street $256bn. Funded by IPO equity and GPU-backed vehicles; widest range of any operator ($180-280bn).",
            [69232, 65832, 69538, 64183, 65948, 72226, 48150], 'low'),
 'CoreWeave': (45, 46, 48, "Committed backlog keeps 2027 capex in line with 2026 (~$35bn), plus ~$7-10bn of new wins: ~1.2 GW a year at $37.5-38.5bn/GW. Key datapoint: management's 2027 framework, capex in line with 2026 on committed backlog only; all YE27 sites are funded but ~$35bn of GPU debt is still to raise. Customer-backed term loans, high yield and GPU ABS.",
               [67762, 71671, 67198, 68538, 67765, 71217], 'med'),
 'Nebius': (40, 30, 28, "Guide $40-45bn for 2027, 'sized for more than a gigawatt' at mostly owned sites (~$10bn for post-2027 sites); I take the low end. 2028 falls to $30bn because Nebius is not signing 2028 contracts yet. Key datapoint: prepayments ($17-20bn) plus IG asset-backed debt ($10-15bn) fund 75-85% of 2027.",
            [68122, 70893, 71064, 67200], 'med'),
}
oldcx = {o: dict(A['capex'][o]['v']) for o in CX}
for o, (a7, a8, a9, why, src, conf) in CX.items():
    x = A['capex'][o]; x['v']['2027'] = a7; x['v']['2028'] = a8; x['v']['2029'] = a9; x['why'] = why; x['src'] = src; x['conf'] = conf
# ---------------- LPS
NOTE = {
 'Amazon': "GW Ranch phase 1, Comanche Peak, Homer City, Matador and NIPSCO; Beaver Valley nuclear PPA from Jan 2027.",
 'Microsoft': "Self-build is light in 2027 (Fairwater 2 and Kilby are 2028 sites); capacity rented from neoclouds sits under the neocloud.",
 'Google': "Includes Anthropic TPU capacity: Beacon Point, Goodnight, Nexus, Corsicana and the Fluidstack sites.",
 'Meta': "Prometheus, El Paso, Tulsa, Becker and Delta Forge carry 2027; Hyperion only adds from 2028.",
 'Oracle': "Abilene is fully delivered; Frontier and Saline ramp in 2027; Lighthouse slips to 3Q28; Jupiter waits on its air permit and gas pipeline.",
 'Stargate': "Milam County and PORTS-Pike (only 800 MW of grid power secured, gas plant slipped to Apr 2029).",
 'SpaceX': "Colossus 2, Starbase (700 MW on its turbine permit), Southaven and Cochise. Musk's +10 GW needs ~8 GW at sites not yet permitted, so most 2027 chips wait for homes.",
 'CoreWeave': "Helios and Core Scientific are ERCOT base load; Lancaster, Polaris Forge and Growler add in 2028.",
 'Nebius': "Kansas City, New Jersey and Alabama; most Nebius capacity is outside the US.",
 'Crusoe': "Abilene expansion for Microsoft is well behind its mid-2027 target (air permit under the TCEQ pause).",
 'Lambda': "No tracked site energizes in 2027-28; Kansas City and leased capacity only.",
 'IREN': "3.2 GW of Sweetwater, Childress and Roscoe confirmed as ERCOT base load on Dec 18.",
 'Nscale': "Texas (Microsoft) in 2027; Monarch (WV) halted after a partial structural collapse.",
 'Rest': "Developer shells without a named tenant (CleanSpark, Rockdale, Colchis, Thad Hill, Switch, QTS): in 2028 the homes exist, but in the wrong hands.",
}
FP = ['2027', '2028']
for o in A['operators']:
    x = A['lps'][o]; v = x['v']; us = x['us']
    row = {p: v[p] * (1 - us) for p in v}
    usv = {p: v[p] * us for p in v}
    old28 = usv['2028']
    usv['2027'], usv['2028'] = US_NEW[o]
    usv['2029'] = usv['2029'] * (usv['2028'] / old28) if old28 else usv['2028']
    for p in ('2027', '2028', '2029'): v[p] = round(usv[p] + row[p], 3)
    x['us_v'] = {p: round(usv[p], 3) for p in v}
    x['us'] = round((usv['2027'] + usv['2028']) / max(v['2027'] + v['2028'], 1e-9), 2)
    top = sorted([s for s in sites if o in s['ops'] and (s['add']['2027'] + s['add']['2028']) > 0], key=lambda s: -(s['add']['2027'] + s['add']['2028']) * s['ops'][o])[:4]
    x['why'] = (f"US {usv['2027']:.1f} / {usv['2028']:.1f} GW in 2027 / 2028 from the site schedule: {trk[o][0]:.2f} / {trk[o][1]:.2f} GW at tracked sites plus {ALLOW_OP[o][0]:.2f} / {ALLOW_OP[o][1]:.2f} GW at existing campuses. "
                + NOTE[o] + " Rest of world is unchanged from the Dec 21 baseline.")
    ids = []
    for s in top:
        for i in s['src']:
            if i not in ids: ids.append(i)
    x['src'] = (ids + [i for i in x['src'] if i not in ids])[:7] or x['src']
A['lps_plan_us'] = dict(v={'2027': 26.5, '2028': 28.4}, why="US AI capacity the capex above pays for: each operator's AI GW (capex ÷ $/GW) times its US share, plus the rest of the market. 2027 is short of energizable shells by ~3-4 GW (mostly SpaceX, Oracle and Meta); 2028 roughly balances, but the spare shells sit with developers that have no tenant.",
                        src=[69232, 65832, 71350, 72361, 71808])
A['funding'] = {
 'Amazon': dict(cfo={'2027': 257.9, '2028': 338.4}, mkt='IG', mk='IG bonds (AA)'),
 'Microsoft': dict(cfo={'2027': 244.0, '2028': 302.8}, mkt='IG', mk='Self-funded; finance leases'),
 'Google': dict(cfo={'2027': 276.2, '2028': 354.2}, mkt='IG', mk='IG bonds (AA+)'),
 'Meta': dict(cfo={'2027': 170.3, '2028': 215.0}, mkt='IG', mk='IG bonds plus off-balance-sheet JVs and private credit (Hyperion, El Paso)'),
 'Oracle': dict(cfo={'2027': 66.4, '2028': 86.8}, mkt='IG', mk='IG/BBB bonds, customer prepayments, vendor finance; landlords carry ~$79bn of campus debt'),
 'SpaceX': dict(cfo={'2027': 113.2, '2028': 193.5}, mkt='EQ', mk='IPO equity plus GPU-backed vehicles'),
 'CoreWeave': dict(cfo={'2027': 19.4, '2028': 33.2}, mkt='HY', mk='Customer-backed delayed-draw term loans, high yield, GPU ABS'),
 'Nebius': dict(cfo={'2027': 18.1, '2028': 26.8}, mkt='HY', mk='Customer prepayments plus IG-rated asset-backed debt'),
}
A['funding_src'] = [69745, 71965, 72504, 71671, 67765, 70893, 65948, 62447]
A['funding_note'] = "CFO is FactSet consensus (FCF + capex). Developers and lessors (Stargate sites, Crusoe, Vantage, Applied Digital, Galaxy, Hyperion-style JVs) are funded off these balance sheets through project finance and private credit and are not in these gaps."
A['as_of'] = AS_OF
json.dump(A, open(W + 'assumptions.json', 'w'), indent=1)
# ---------------- dps
need = set()
for sec in ('capex', 'lps'):
    for o in A['operators']: need |= set(A[sec][o]['src'])
for s in sites: need |= set(s['src'])
need |= set(SJ['gating']['src']) | set(SJ['allowance']['src']) | set(A['lps_plan_us']['src']) | set(A['funding_src'])
added = []
for i in sorted(need):
    if str(i) in D: continue
    e = ev.get(i)
    if not e: print('MISSING', i); continue
    D[str(i)] = dict(d=e['event_date'], t=tk.get(e['research_id'], ''), x=e['evidence_text'][:260], s=(e['primary_source'] or '')[:60]); added.append(i)
json.dump(D, open(W + 'dps.json', 'w'), indent=0, ensure_ascii=False)
print('added dps', len(added), 'total', len(D))
print({o: (oldcx[o]['2027'], oldcx[o]['2028'], '->', CX[o][0], CX[o][1]) for o in CX})
