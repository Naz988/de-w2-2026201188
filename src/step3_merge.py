import pandas as pd

orders = pd.read_parquet("clean_orders.parquet")
cust = pd.read_parquet("clean_customers.parquet")

import sys
raw = pd.read_json(f"customers_{sys.argv[1]}.jsonl", lines=True)
try:
    orders.merge(raw[["customer_id", "city"]], on="customer_id", how="left", validate="m:1")
    print("XAM customers ilə validate keçdi")
except pd.errors.MergeError as e:
    print("XAM customers ilə validate XƏTA verdi (dublikat müştəri var):", str(e)[:80])
print("customers unikal customer_id:", cust["customer_id"].is_unique)
m = orders.merge(cust[["customer_id", "city"]], on="customer_id", how="left",
                 validate="m:1", indicator=True)
print(m["_merge"].value_counts())
orph = m[m["_merge"] == "left_only"]
print("Müştərisi tapılmayan sifariş:", len(orph), "| məbləği:", round(orph["amount"].sum(), 2))
print("Ümumi sifariş:", len(m), "| pay: %.2f%%" % (100 * len(orph) / len(m)))

orph.drop(columns="_merge").to_parquet("orphan_orders.parquet", index=False)
m[m["_merge"] == "both"].drop(columns="_merge").to_parquet("merged.parquet", index=False)
print("merged.parquet (müştərisi olan):", (m['_merge'] == 'both').sum(), "sətir")
