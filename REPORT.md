# Həftə 2 Hesabatı (ID: 2026201188)

## Sətir sayları
- orders: başlanğıc **61 529** → son **60 448** (cəmi atılan 1 081)
- customers: başlanğıc **2 213** → son **2 188** (atılan 25)

## Atılan sətir qrupları və səbəbləri
| Qrup | Sətir | Səbəb |
|---|---|---|
| orders tam dublikat | 341 | eyni sətir iki dəfə yazılıb (unikallıq) |
| orders amount = "N/A" | 167 | məbləğ naməlum; doldurmaq gəliri uydurardı (tamlıq) |
| orders mənfi məbləğ | 323 | sifariş məbləği mənfi ola bilməz (düzgünlük) |
| orders gələcək tarix (15.03.2027) | 124 | tarix hesabat dövründən sonradır (vaxtında olma) |
| orders outlier | 126 | amount > 1440.28 (log-IQR x3), median-dan (≈33) yüzlərlə dəfə böyük (dəqiqlik) |
| customers tam dublikat | 25 | eyni müştəri iki dəfə yazılıb (unikallıq) |

Standartlaşdırma (sətir atılmadı): şəhər 11 yazılışdan 4-ə endi (1358 sətir dəyişdi), status Completed/completed birləşdi (15 058 sətir), telefon vahid +994 formatına gəldi (2188 sətir). 108 müştərinin emaili boşdur, NULL saxlanıldı.

## Birləşdirmə
Xam customers cədvəli ilə `validate="m:1"` xəta verdi (dublikat müştəri). Dublikatlar silindikdən sonra keçdi. `indicator=True` nəticəsi: 59 615 sifariş `both`, **833 sifarişin müştərisi tapılmadı** (`left_only`, 1,38%, cəmi məbləğ 37 072.06). Bu sifarişləri şəhərsiz analitikaya qatmadım, `orphan_orders` kimi ayrıca saxladım.

## Outlier qərarı
Outlier-ləri **sildim**. Səbəb: təxminən x500 böyükdür (max 173 575, median 32.89), dəyərlər real satış yox, daxiletmə səhvinə bənzəyir; saxlasaydım şəhər×ay gəlirini təhrif edərdi.

## Analitika (yalnız completed sifarişlər)
- 4(b) 1-ci və 2-ci sifariş arası günlərin medianı: **8.5 gün**
- 4(c) Ən çox gəlir: **Lənkəran, oktyabr (10)** = 32 717.38; ən çox gəlirli ay: oktyabr (118 138.68); ən çox gəlirli şəhər: Lənkəran (345 908.05)

## pandas və Polars
Nəticələr eynidir (48 qrup, `math.isclose`). Müddət (3 ölçmənin ortası, CSV-dən başlayaraq): Polars lazy **0.042 s**, pandas **0.151 s**. Fərq: Polars lazy plan sütunları və filtrləri optimallaşdırır (explain çıxışı `polars_explain.txt`-dədir: müştəri faylından yalnız 2/4 sütun oxunur (PROJECT 2/4 COLUMNS), filter join-dən əvvəl icra edilir).

## Məsləhətlərdən öyrəndiklərim
- `df.sample(8, random_state=1)` ilə təsadüfi sətirlərə baxmaq head()-dən çox problem göstərdi.
- `lf.explain(optimized=True)` Polars-ın filtri join-dən əvvəl apardığını göstərdi.

## Dublikat müştəri sualı
Müştəri cədvəlində dublikat olsa, merge zamanı sifarişlər təkrarlanar və gəlir şişər; `validate="m:1"` bunu xəta ilə tutdu.



Sürət fərqi: Polars lazy təxminən 3,6 dəfə sürətlidir (0.151 / 0.042).

## İlk baxışda 3 şübhəli məqam
1. amount sütununda 168 boş/N/A dəyər və 324 mənfi məbləğ var.
2. Şəhər adı 11 fərqli yazılışdadır (Bakı, BAKU, baki, Gence, GANJA…).
3. 341 sifariş və 25 müştəri sətri tam dublikatdır; 847 sifarişin müştərisi cədvəldə yoxdur.
