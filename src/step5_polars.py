import sys, time, statistics as st, math
import pandas as pd
import polars as pl

sid = sys.argv[1]
THRESH = float(open("outlier_threshold.txt").read())
CITY = {"bakı": "Bakı", "baku": "Bakı", "baki": "Bakı", "gəncə": "Gəncə", "gence": "Gəncə",
        "ganja": "Gəncə", "sumqayıt": "Sumqayıt", "sumgait": "Sumqayıt",
        "lənkəran": "Lənkəran", "lankaran": "Lənkəran"}

def polars_lazy():
    cust = (pl.scan_ndjson(f"customers_{sid}.jsonl")
            .unique(subset="customer_id", keep="first", maintain_order=True)
            .with_columns(pl.col("city").str.strip_chars().str.to_lowercase().replace(CITY))
            .select("customer_id", "city"))
    orders = (pl.scan_csv(f"orders_{sid}.csv", infer_schema=False)
              .unique(maintain_order=True)
              .unique(subset="order_id", keep="first", maintain_order=True)
              .with_columns(pl.col("amount").cast(pl.Float64, strict=False),
                            pl.col("customer_id").cast(pl.Int64),
                            pl.col("order_date").str.to_date("%d.%m.%Y"),
                            pl.col("status").str.strip_chars().str.to_lowercase())
              .filter(pl.col("amount").is_not_null() & (pl.col("amount") > 0)
                      & (pl.col("order_date") <= pl.date(2026, 12, 31))
                      & (pl.col("amount") <= THRESH)
                      & (pl.col("status") == "completed")))
    return (orders.join(cust, on="customer_id", how="inner")
            .with_columns(pl.col("order_date").dt.month().alias("month"))
            .group_by("city", "month").agg(pl.col("amount").sum().alias("gelir"))
            .sort("city", "month"))

def pandas_way():
    # polars ilə eyni addımlar: xam fayldan başlayır
    c = pd.read_json(f"customers_{sid}.jsonl", lines=True).drop_duplicates(subset="customer_id")
    c["city"] = c["city"].str.strip().str.lower().map(CITY)
    o = pd.read_csv(f"orders_{sid}.csv", dtype=str).drop_duplicates().drop_duplicates(subset="order_id")
    o["customer_id"] = o["customer_id"].astype(int)
    o["amount"] = pd.to_numeric(o["amount"], errors="coerce")
    o["order_date"] = pd.to_datetime(o["order_date"], format="%d.%m.%Y")
    o["status"] = o["status"].str.strip().str.lower()
    o = o[o["amount"].notna() & (o["amount"] > 0) & (o["order_date"] <= "2026-12-31")
          & (o["amount"] <= THRESH) & (o["status"] == "completed")]
    d = o.merge(c[["customer_id", "city"]], on="customer_id", how="inner")
    d["month"] = d["order_date"].dt.month
    return d.groupby(["city", "month"])["amount"].sum().reset_index().sort_values(["city", "month"])

def med3(fn):
    ts = []
    for _ in range(3):
        t = time.perf_counter(); fn(); ts.append(time.perf_counter() - t)
    return st.median(ts)

lf = polars_lazy()
plan = lf.explain(optimized=True)
print("===== explain(optimized=True) =====")
print(plan)
open("polars_explain.txt", "w", encoding="utf-8").write(plan)

pl_res = lf.collect()
pd_res = pandas_way()
a = {(r["city"], r["month"]): r["gelir"] for r in pl_res.to_dicts()}
b = {(r.city, r.month): r.amount for r in pd_res.itertuples()}
same = a.keys() == b.keys() and all(math.isclose(a[k], b[k], rel_tol=1e-9) for k in a)
print("\nPolars və pandas nəticələri eynidir:", same, "| qrup sayı:", len(a))

tp = med3(lambda: lf.collect())
tpd = med3(pandas_way)
print(f"Polars lazy (təmizləmə+4a, CSV-dən): {tp:.3f} s")
print(f"pandas (eyni addımlar, CSV-dən): {tpd:.3f} s")
