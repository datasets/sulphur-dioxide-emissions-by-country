"""Build data/*.csv from the CEDS files in archive/.
    python3 scripts/build.py        (standard library only)

by-country.csv             SO2 by country and year since 1750
by-country-and-source.csv  the same since 1970, split into seven sources
world-by-source.csv        the world by source and year since 1750, ships and planes between countries included
regions.csv                the world, continents, the EU and international transport by year
summary.csv                one row per country: newest year, share, rank and peak

All figures are in kilotonnes (thousand tonnes). Country names and regions are in scripts/countries.csv.
Stops if columns, units, sectors or the list of countries change, a year is missing, a figure is blank or
negative, or the country, sector and world files don't add up to each other.
"""
import csv, gzip, io, math, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIRST, KNOWN_LAST, SECTORS_FROM = 1750, 2023, 1970
TRANSPORT = "International shipping and aviation"
SOURCES = {
    "Power and heat plants": ["1A1a_Electricity-autoproducer", "1A1a_Electricity-public", "1A1a_Heat-production"],
    "Oil, gas and coal production": ["1A1bc_Other-transformation", "1B1_Fugitive-solid-fuels", "1B2_Fugitive-petr", "1B2b_Fugitive-NG-distr", "1B2b_Fugitive-NG-prod",
                                     "1B2d_Fugitive-other-energy", "7A_Fossil-fuel-fires"],
    "Factories and smelters": ["1A2a_Ind-Comb-Iron-steel", "1A2b_Ind-Comb-Non-ferrous-metals", "1A2c_Ind-Comb-Chemicals", "1A2d_Ind-Comb-Pulp-paper", "1A2e_Ind-Comb-Food-tobacco",
                               "1A2f_Ind-Comb-Non-metalic-minerals", "1A2g_Ind-Comb-Construction", "1A2g_Ind-Comb-machinery", "1A2g_Ind-Comb-mining-quarying", "1A2g_Ind-Comb-other",
                               "1A2g_Ind-Comb-textile-leather", "1A2g_Ind-Comb-transpequip", "1A2g_Ind-Comb-wood-products", "2A1_Cement-production", "2A2_Lime-production",
                               "2Ax_Other-minerals", "2B2_Chemicals-Nitric-acid", "2B3_Chemicals-Adipic-acid", "2B_Chemical-industry", "2C1_Iron-steel-alloy-prod",
                               "2C3_Aluminum-production", "2C4_Non-Ferrous-other-metals", "2D_Chemical-products-manufacture-processing", "2D_Degreasing-Cleaning",
                               "2D_Other-product-use", "2D_Paint-application", "2H_Pulp-and-paper-food-beverage-wood", "2L_Other-process-emissions"],
    "Homes, offices and farms": ["1A4a_Commercial-institutional", "1A4b_Residential", "1A4c_Agriculture-forestry-fishing"],
    "Domestic transport": ["1A3aii_Domestic-aviation", "1A3b_Road", "1A3c_Rail", "1A3di_Oil_Tanker_Loading", "1A3dii_Domestic-navigation", "1A3eii_Other-transp"],
    "International shipping": ["1A3di_International-shipping"],
    "International aviation": ["1A3ai_International-aviation"],
    "Waste and other": ["1A5_Other-unspecified", "3B_Manure-management", "3D_Rice-Cultivation", "3D_Soil-emissions", "3E_Enteric-fermentation", "3I_Agriculture-other",
                        "5A_Solid-waste-disposal", "5C_Waste-combustion", "5D_Wastewater-handling", "5E_Other-waste-handling", "6A_Other-in-total", "6B_Other-not-in-total",
                        "7BC_Indirect-N2O-non-agricultural-N"]}
GROUP = {s: g for g, ss in SOURCES.items() for s in ss}
COUNTRY_SOURCES = [("Power and heat plants", "power_and_heat_kt"), ("Oil, gas and coal production", "fuel_production_kt"), ("Factories and smelters", "factories_and_smelters_kt"),
                   ("Homes, offices and farms", "homes_offices_farms_kt"), ("Domestic transport", "domestic_transport_kt"), ("Waste and other", "waste_and_other_kt")]


def stop(msg):
    raise SystemExit(f"build: {msg}")


def table(text, idcols, first):
    """{ids: {year: kt}} from a CEDS file with one column per year."""
    rows = list(csv.reader(io.StringIO(text)))
    head, n = rows[0], len(idcols) + 2
    years = [int(h[1:]) for h in head[n:]]
    if head[:n] != ["em"] + idcols + ["units"] or years != list(range(first, years[-1] + 1)) or years[-1] < KNOWN_LAST:
        stop(f"columns changed: {head[:n]} {years[0]}-{years[-1]}")
    out = {}
    for r in rows[1:]:
        if r[0] != "SO2" or r[n - 1] != "ktSO2" or len(r) != len(head):
            stop(f"unexpected row {r[:n]}")
        k = tuple(r[1:n - 1])
        if k in out:
            stop(f"repeated key {k}")
        v = [float(x) for x in r[n:]]  # float('') stops the build
        if any(math.isnan(x) or x < 0 for x in v):
            stop(f"blank or negative figure for {k}")
        out[k] = dict(zip(years, v))
    return out


A = ROOT / "archive"
total = {k[0]: v for k, v in table((A / "so2-by-country.csv").read_text(encoding="utf-8"), ["country"], FIRST).items()}
world = {k[0]: v for k, v in table((A / "so2-world-by-sector.csv").read_text(encoding="utf-8"), ["sector"], FIRST).items()}
split = table(gzip.decompress((A / f"so2-by-country-and-sector-from-{SECTORS_FROM}.csv.gz").read_bytes()).decode(), ["country", "sector"], SECTORS_FROM)
with open(ROOT / "scripts" / "countries.csv", encoding="utf-8") as f:
    names = {r["ceds_code"]: r for r in csv.DictReader(f)}

if set(total) != set(names) | {"global"}:
    stop(f"the list of countries changed: {set(total) ^ (set(names) | {'global'})}")
if set(world) != set(GROUP) or not {s for _, s in split} <= set(GROUP):
    stop(f"the list of sectors changed: {set(world) ^ set(GROUP)}")
years = sorted(total["chn"])
last = years[-1]
if max(split["chn", "1A1a_Electricity-public"]) != last or max(world["1A3b_Road"]) != last:
    stop("the three files end in different years")

W = {y: sum(t[y] for t in total.values()) for y in years}
bysource = {c: {g: dict.fromkeys(range(SECTORS_FROM, last + 1), 0.0) for g in SOURCES} for c in total}
for (c, s), v in split.items():
    for y, x in v.items():
        bysource[c][GROUP[s]][y] += x
for y in years:
    if abs(W[y] - sum(v[y] for v in world.values())) > 0.01:
        stop(f"countries and sectors give different world totals for {y}")
    if y >= SECTORS_FROM:
        for c in total:
            if abs(total[c][y] - sum(bysource[c][g][y] for g in SOURCES)) > 0.01:
                stop(f"sectors don't add up to the total for {c} {y}")
        for c in names:
            if bysource[c]["International shipping"][y] or bysource[c]["International aviation"][y]:
                stop(f"international transport is now given by country: {c} {y}")

# CEDS has zeros, not estimates, for Guam from 1960.
gaps = {(c, y) for c in names for y in years if total[c][y] == 0 and any(total[c][z] > 0 for z in range(FIRST, y))}
if {c for c, _ in gaps} - {"gum"}:
    stop(f"zeros after earlier figures in {({c for c, _ in gaps})}")
kt = lambda x: f"{x:.3f}"
order = sorted(names, key=lambda c: names[c]["country"])
ids = lambda c: [names[c]["country"], names[c]["iso3"]]


def write(name, header, rows):
    (ROOT / "data").mkdir(exist_ok=True)
    with open(ROOT / "data" / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    print(f"data/{name}: {len(rows)} rows")


write("by-country.csv", ["country", "iso3", "year", "so2_kt"],
      [ids(c) + [y, "" if (c, y) in gaps else kt(total[c][y])] for c in order for y in years])
write("by-country-and-source.csv", ["country", "iso3", "year"] + [col for _, col in COUNTRY_SOURCES],
      [ids(c) + [y] + ["" if (c, y) in gaps else kt(bysource[c][g][y]) for g, _ in COUNTRY_SOURCES] for c in order for y in range(SECTORS_FROM, last + 1)])
write("world-by-source.csv", ["source", "year", "so2_kt"],
      [["All sources", y, kt(W[y])] for y in years] + [[g, y, kt(sum(world[s][y] for s in SOURCES[g]))] for g in SOURCES for y in years])
regions = {"World": list(total)}
for r in ("Africa", "Asia", "Europe", "North America", "Oceania", "South America"):
    regions[r] = [c for c in names if names[c]["region"] == r]
if sum(map(len, regions.values())) != 2 * len(total) - 1:
    stop("a country has no region")
regions["European Union"] = [c for c in names if names[c]["eu"] == "yes"]
if len(regions["European Union"]) != 27:
    stop("the EU does not have 27 members")
regions[TRANSPORT] = ["global"]
write("regions.csv", ["region", "year", "so2_kt"], [[r, y, kt(sum(total[c][y] for c in cs))] for r, cs in regions.items() for y in years])

rank = {c: i + 1 for i, c in enumerate(sorted((c for c in names if (c, last) not in gaps), key=lambda c: -total[c][last]))}
summary = []
for c in sorted(rank, key=rank.get):
    peak = max(years, key=lambda y: total[c][y])
    summary.append(ids(c) + [names[c]["region"], last, kt(total[c][last]), rank[c], f"{100 * total[c][last] / W[last]:.2f}", peak, kt(total[c][peak]),
                             f"{100 * (total[c][last] / total[c][peak] - 1):.1f}", kt(total[c][last - 10])])
write("summary.csv", ["country", "iso3", "region", "latest_year", "latest_kt", "rank", "share_of_world_pct", "peak_year", "peak_kt", "change_since_peak_pct", "ten_years_earlier_kt"], summary)
print(f"{FIRST}-{last}; world {W[last]:.0f} kt in {last}")
