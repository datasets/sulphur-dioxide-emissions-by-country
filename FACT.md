# Fact sheet (excluded from DataHub sync)
Print everything below with one paste, from the dataset folder:

```
python3 - <<'E'
import csv
L=lambda n:list(csv.DictReader(open('data/'+n))); Y=range(1750,2024)
C={(r['country'],int(r['year'])):float(r['so2_kt'] or 0) for r in L('by-country.csv')}
W={(r['source'],int(r['year'])):float(r['so2_kt']) for r in L('world-by-source.csv')}
R={(r['region'],int(r['year'])):float(r['so2_kt']) for r in L('regions.csv')}
P={(r['country'],int(r['year'])):float(r['power_and_heat_kt'] or 0) for r in L('by-country-and-source.csv')}
pc=lambda a,b:round(100*(b/a-1),1)
print('countries',len({k[0] for k in C}),'; highest country-year',sorted(((v,k) for k,v in C.items()),reverse=True)[:2])
for c in ('China','India','United States','United Kingdom'):
    m=max(Y,key=lambda y:C[c,y]); print(c,'peak',m,C[c,m],'; 2006',C[c,2006],'; 2023',C[c,2023],'; since peak %',pc(C[c,m],C[c,2023]),'; since 2006 %',pc(C[c,2006],C[c,2023]))
m=max(Y,key=lambda y:R['European Union',y]); print('EU peak',m,R['European Union',m],'2023',R['European Union',2023],pc(R['European Union',m],R['European Union',2023]))
w=lambda y:W['All sources',y]; m=max(Y,key=w); print('world peak',m,w(m),'2023',w(2023),'ratio',round(w(2023)/w(m),3),'; years since 1950 below 2023',[y for y in range(1950,2024) if w(y)<w(2023)],'; 1955',w(1955),'1956',w(1956))
print('ships 2019, 2020, 2023',[W['International shipping',y] for y in (2019,2020,2023)])
print('power and heat: China 2006, 2023',P['China',2006],P['China',2023],pc(P['China',2006],P['China',2023]),'; India',P['India',2006],P['India',2023],pc(P['India',2006],P['India',2023]),'; India/China',round(P['India',2023]/P['China',2023],2),'; US peak',max((P['United States',y],y) for y in range(1970,2024)),'US 2023',P['United States',2023],'; Russia, everything',C['Russia',2023])
print('China minus India 2022, 2023',[round(C['China',y]-C['India',y]) for y in (2022,2023)],'; India 2023 / ministry figure for China (2,380)',round(C['India',2023]/2380,1),'; China without power and heat 2023',round(C['China',2023]-P['China',2023]))
print('largest power and heat 2023',sorted(((P[c,y],c) for c,y in P if y==2023),reverse=True)[:3])
print('UK 1760-1770',[(y,round(C['United Kingdom',y],1)) for y in range(1760,1771)],'; last year before the peak below 2023',max(y for y in range(1750,1970) if C['United Kingdom',y]<C['United Kingdom',2023]))
print('top ten 2023',[(r['country'],r['latest_kt'],r['share_of_world_pct']) for r in L('summary.csv')[:10]]); print('Kosovo 1999, 2000',C['Kosovo',1999],C['Kosovo',2000])
E
```

Printed on 23 December 2026:

```
countries 220 ; highest country-year [(37848.804, ('China', 2006)), (37417.419, ('China', 2007))]
China peak 2006 37848.804 ; 2006 37848.804 ; 2023 10823.155 ; since peak % -71.4 ; since 2006 % -71.4
India peak 2018 10639.604 ; 2006 6232.42 ; 2023 9854.564 ; since peak % -7.4 ; since 2006 % 58.1
United States peak 1973 29991.023 ; 2006 10964.761 ; 2023 1492.493 ; since peak % -95.0 ; since 2006 % -86.4
United Kingdom peak 1970 6030.244 ; 2006 706.265 ; 2023 111.61 ; since peak % -98.1 ; since 2006 % -84.2
EU peak 1980 33659.457 2023 1208.812 -96.4
world peak 1979 137851.721 2023 69097.044 ratio 0.501 ; years since 1950 below 2023 [1950, 1951, 1952, 1953, 1954, 1955, 2020, 2021, 2022] ; 1955 68389.008 1956 73222.817
ships 2019, 2020, 2023 [10418.753, 1966.83, 2407.169]
power and heat: China 2006, 2023 16180.573 1516.054 -90.6 ; India 3421.575 6226.941 82.0 ; India/China 4.11 ; US peak (17388.748, 1977) US 2023 789.172 ; Russia, everything 5452.665
China minus India 2022, 2023 [591, 969] ; India 2023 / ministry figure for China (2,380) 4.1 ; China without power and heat 2023 9307
largest power and heat 2023 [(6226.941, 'India'), (2273.313, 'Türkiye'), (2042.777, 'Russia')]
UK 1760-1770 [(1760, 101.0), (1761, 110.5), (1762, 110.3), (1763, 110.9), (1764, 112.0), (1765, 110.6), (1766, 124.1), (1767, 123.3), (1768, 124.9), (1769, 125.8), (1770, 127.0)] ; last year before the peak below 2023 1765
top ten 2023 [('China', '10823.155', '15.66'), ('India', '9854.564', '14.26'), ('Russia', '5452.665', '7.89'), ('Saudi Arabia', '3432.885', '4.97'), ('Indonesia', '3106.980', '4.50'), ('Iran', '2967.023', '4.29'), ('South Africa', '2935.030', '4.25'), ('Türkiye', '2880.035', '4.17'), ('Mexico', '2048.459', '2.96'), ('United States', '1492.493', '2.16')]
Kosovo 1999, 2000 0.068 93.446
```

Not from the data: China's own total for 2023 (238.0万吨, 2.38 million tonnes) is from the Ministry of Ecology and Environment's 2023 statistical report, https://www.mee.gov.cn/hjzl/sthjzk/sthjtjnb/202412/t20241231_1099687.shtml . Power and heat supply is 33.6% of its 180.3万吨 from industry, about 0.61 million tonnes, against 1.5 million here, so most of the gap is elsewhere. The 2017 satellite study is Li and others, https://www.nature.com/articles/s41598-017-14639-8 : "India is now surpassing China as the world's largest emitter of anthropogenic SO2". The 8–14% uncertainty (roughly a 5–95% confidence interval) is cited in Hoesly and others 2018, section 3.5, from Smith and others 2011. The ship fuel limit (3.50% to 0.50% from 1 January 2020) is from the International Maritime Organization.
