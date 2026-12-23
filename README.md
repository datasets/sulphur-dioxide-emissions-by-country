China emitted 38 million tonnes of sulphur dioxide in 2006, more than any other country before or since. On these estimates it has cut that by 71%, to 11 million tonnes in 2023, close to India's 10 million. China's own count is far lower. Sulphur dioxide is the gas behind acid rain, mostly from burning coal and oil and smelting metal. The data covers 220 countries and territories since 1750, and shows what emits it.

Updated quarterly, when there is something new. The newest year is 2023.

## What stands out

- **The world has halved its emissions.** They peaked at 138 million tonnes in 1979 and were 69 million in 2023. Only 2020–2022 have been lower since the mid-1950s.
- **Power stations in China and India went opposite ways.** China's, with its heating plants, emit 91% less than in 2006 and India's 82% more: 6.2 million tonnes in 2023, more than Russia emits from everything.
- **Ships went from 10 million tonnes to 2 million in a year.** On 1 January 2020 a [global limit](https://www.imo.org/en/MediaCentre/HotTopics/Pages/Sulphur-2020.aspx) cut the sulphur allowed in ship fuel from 3.5% to 0.5%.
- **Europe and America did it first.** Today's 27 European Union countries have cut emissions by 96% since 1980, and the US by 95% since 1973.
- **Britain is back to the 1760s.** It emitted 6 million tonnes in 1970 and about 110,000 in 2023, roughly what these estimates give for 1765.

## Data

- `data/by-country.csv`: sulphur dioxide by country and year since 1750.
- `data/summary.csv`: one row per country, with its newest figure, rank, share of the world total, and peak year. Start here.
- `data/by-country-and-source.csv`: by country since 1970, split into power and heat, fuel production, industry, homes and farms, transport, and other.
- `data/world-by-source.csv`: the world total by source since 1750.
- `data/regions.csv`: the world, continents and the EU.

Figures are in thousand tonnes. Ships and planes travelling between countries belong to no country, so the countries add up to less than the world.

## Caveats

- **These are estimates, not measurements.** They come from fuel use and its sulphur content, adjusted to national figures where those exist. The world total is uncertain by [roughly 8–14%](https://gmd.copernicus.org/articles/11/369/2018/); single countries and recent years can be much further out.
- **China's own figure is far lower.** Its environment ministry counted [2.4 million tonnes](https://www.mee.gov.cn/hjzl/sthjzk/sthjtjnb/202412/t20241231_1099687.shtml) in 2023, against 10.8 million here, which would put it far below India. Most of the gap is outside power and heating plants. A 2017 [satellite study](https://www.nature.com/articles/s41598-017-14639-8) also found a steep fall in China, with India overtaking it.
- **The drop for ships is calculated.** It assumes ships followed the new rule, with an allowance for those that didn't.
- **Figures before 1960 are rough.** They rest on historical records of fuel, metals and population.
- **Today's borders are used throughout.** Russia and Ukraine have separate Soviet-era figures, for example. Kosovo's are close to zero before 2000, probably because its power stations are counted under Serbia.
- **Not counted:** volcanoes, wildfires and the burning of crop waste.

For the US government's own figures, see [US air pollutant emissions](https://datahub.io/core/us-air-pollutant-emissions).

## Source and licence

Source: Hoesly, R. and others (2025), [CEDS v_2025_03_18 Aggregate Data](https://zenodo.org/records/15059443), from the Community Emissions Data System at the Pacific Northwest National Laboratory, downloaded on 23 December 2026. The files used here are in [`archive/`](https://github.com/datasets/sulphur-dioxide-emissions-by-country/tree/main/archive).

Licence: CC BY 4.0. The Zenodo record gives the licence as "Creative Commons Attribution 4.0 International". DataHub grouped the sectors and added up the regions; the authors do not endorse this copy.

## Upkeep

Living: a [GitHub Actions workflow](https://github.com/datasets/sulphur-dioxide-emissions-by-country/blob/main/.github/workflows/update.yml) looks for a new CEDS release in January, April, July and October. The last was in March 2025. The build stops if countries, sectors or units change, a year is missing, the totals don't add up, or a new release can't be read. To refresh by hand, run `scripts/fetch.py` and then `scripts/build.py` (Python 3, standard library only).
