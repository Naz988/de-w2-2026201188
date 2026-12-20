import sys, csv, unicodedata
import numpy as np
import pandas as pd

sid = sys.argv[1]
orders = pd.read_csv(f"orders_{sid}.csv", dtype=str)
cust = pd.read_json(f"customers_{sid}.jsonl", lines=True)
orders["order_id"] = orders["order_id"].astype(int)
orders["customer_id"] = orders["customer_id"].astype(int)
START_ORD, START_CUST = len(orders), len(cust)
CUTOFF = pd.Timestamp("2026-12-31")
log = []

def add(olcu, step, before, after, reason):
    log.append([olcu, step, before, after, before - after, reason])
    print(f"{step}: {before} -> {after} (təsir: {before - after})")

# ---------- CUSTOMERS ----------
n = len(cust)
cust["email_bos"] = cust["email"].isna()
print("email boş (tamlıq):", cust["email"].isna().sum())
log.append(["tamlıq", "customers: boş email (saxlandı)", n, n, int(cust["email"].isna().sum()),
            "email boşdur; uydurma doldurmadım, NULL saxladım"])

n0 = len(cust); cust = cust.drop_duplicates()
add("unikallıq", "customers: tam dublikat silindi", n0, len(cust), "tam eyni sətirlər təkrarlanıb")
n0 = len(cust); cust = cust.drop_duplicates(subset="customer_id", keep="first")
add("unikallıq", "customers: customer_id təkrarı silindi", n0, len(cust), "merge validate m:1 üçün unikal açar lazımdır")

CITY = {"bakı": "Bakı", "baku": "Bakı", "baki": "Bakı",
        "gəncə": "Gəncə", "gence": "Gəncə", "ganja": "Gəncə",
        "sumqayıt": "Sumqayıt", "sumgait": "Sumqayıt",
        "lənkəran": "Lənkəran", "lankaran": "Lənkəran"}
before_vars = cust["city"].nunique()
key = cust["city"].map(lambda s: unicodedata.normalize("NFC", s).strip().lower())
changed = int((cust["city"] != key.map(CITY)).sum())
cust["city"] = key.map(CITY)
assert cust["city"].notna().all()
log.append(["ardıcıllıq", "customers: şəhər adları standartlaşdı", len(cust), len(cust), changed,
            f"{before_vars} fərqli yazılış -> {cust['city'].nunique()} standart şəhər"])
print("city variantları:", before_vars, "->", cust["city"].nunique(), "| dəyişən sətir:", changed)

digits = cust["phone"].str.replace(r"\D", "", regex=True)
newphone = "+994" + digits.str[-9:]
changed = int((cust["phone"] != newphone).sum())
cust["phone"] = newphone
log.append(["ardıcıllıq", "customers: telefon formatı +994XXXXXXXXX", len(cust), len(cust), changed,
            "3 fərqli telefon formatı vahid formata gətirildi"])

# ---------- ORDERS ----------
n0 = len(orders); orders = orders.drop_duplicates()
add("unikallıq", "orders: tam dublikat silindi", n0, len(orders), "tam eyni sifariş sətri iki dəfə yazılıb")
n0 = len(orders); orders = orders.drop_duplicates(subset="order_id", keep="first")
add("unikallıq", "orders: order_id təkrarı", n0, len(orders), "order_id unikal olmalıdır")

orders["amount"] = pd.to_numeric(orders["amount"], errors="coerce")
n0 = len(orders); orders = orders[orders["amount"].notna()]
add("tamlıq/düzgünlük", "orders: amount 'N/A' (ədəd deyil) silindi", n0, len(orders),
    "məbləğ naməlumdur; median ilə doldurmaq gəliri uydurardı")
n0 = len(orders); orders = orders[orders["amount"] > 0]
add("düzgünlük", "orders: mənfi/sıfır məbləğ silindi", n0, len(orders), "sifariş məbləği mənfi ola bilməz")

orders["order_date"] = pd.to_datetime(orders["order_date"], format="%d.%m.%Y")
n0 = len(orders); orders = orders[orders["order_date"] <= CUTOFF]
add("vaxtında olma", "orders: gələcək tarix (2027) silindi", n0, len(orders),
    "tarix 2026-12-31-dən sonradır, mümkün deyil")

low = orders["status"].str.strip().str.lower()
chg = int((orders["status"] != low).sum()); orders["status"] = low
log.append(["ardıcıllıq", "orders: status kiçik hərfə salındı", len(orders), len(orders), chg,
            "Completed/completed eyni status sayılır"])

logamt = np.log(orders["amount"])
q1, q3 = logamt.quantile([.25, .75]); iqr = q3 - q1
THRESH = float(np.exp(q3 + 3 * iqr))
print("outlier həddi (log-IQR x3):", round(THRESH, 2))
n0 = len(orders); orders = orders[orders["amount"] <= THRESH]
add("dəqiqlik", "orders: outlier (təxminən x500 səhv) silindi", n0, len(orders),
    f"amount > {THRESH:.2f}; median-dan yüzlərlə dəfə böyük, daxiletmə səhvi kimi görünür")

with open("outlier_threshold.txt", "w") as f:
    f.write(str(THRESH))
cust.to_parquet("clean_customers.parquet", index=False)
orders.to_parquet("clean_orders.parquet", index=False)

with open("cleaning_log.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.writer(f)
    w.writerow(["ölçü", "addım", "əvvəl_sətir", "sonra_sətir", "təsir_edən_sətir", "səbəb"])
    w.writerows(log)
print(f"\nORDERS: başlanğıc {START_ORD} -> son {len(orders)} | CUSTOMERS: başlanğıc {START_CUST} -> son {len(cust)}")
