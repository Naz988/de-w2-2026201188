import pandas as pd

m = pd.read_parquet("merged.parquet")
done = m[m["status"] == "completed"].copy()
print("tamamlanmış sifariş:", len(done))
done["month"] = done["order_date"].dt.month

pivot = done.pivot_table(index="city", columns="month", values="amount", aggfunc="sum", fill_value=0).round(2)
print("\n(a) Şəhər x ay gəliri:")
print(pivot.to_string())
pivot.to_csv("pivot_city_month.csv", encoding="utf-8")

allo = m.sort_values(["customer_id", "order_date", "order_id"])
allo["n"] = allo.groupby("customer_id").cumcount() + 1
first = allo[allo["n"] == 1].set_index("customer_id")["order_date"]
second = allo[allo["n"] == 2].set_index("customer_id")["order_date"]
gap = (second - first.reindex(second.index)).dt.days
print("\n(b) 1-ci və 2-ci sifariş arası gün medianı:", gap.median(),
      "| 2+ sifarişi olan müştəri:", len(gap))

st = pivot.stack()
c, a = st.idxmax()
print("\n(c) Ən çox gəlir (şəhər, ay):", (c, int(a)), "->", round(st.max(), 2))
print("    Ən çox gəlirli ay (bütün şəhərlər):", int(pivot.sum().idxmax()), "->", round(pivot.sum().max(), 2))
print("    Ən çox gəlirli şəhər:", pivot.sum(axis=1).idxmax(), "->", round(pivot.sum(axis=1).max(), 2))
