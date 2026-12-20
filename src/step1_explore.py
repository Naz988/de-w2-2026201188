import sys
import pandas as pd

sid = sys.argv[1]
orders = pd.read_csv(f"orders_{sid}.csv")
cust = pd.read_json(f"customers_{sid}.jsonl", lines=True)

for name, df in [("ORDERS", orders), ("CUSTOMERS", cust)]:
    print("=" * 15, name, "shape:", df.shape)
    df.info()
    print("--- isna().sum():")
    print(df.isna().sum())
    print("--- tam dublikat sətir:", df.duplicated().sum())

print("\n--- orders.status value_counts:")
print(orders["status"].value_counts())
print("\n--- customers.city value_counts:")
print(cust["city"].value_counts())

num = pd.to_numeric(orders["amount"], errors="coerce")
print("\namount ədədə çevrilmir (N/A):", num.isna().sum())
print("amount mənfi:", (num < 0).sum())
print("amount max:", num.max(), "| median:", num.median())
print("customer_id dublikat (customers):", cust["customer_id"].duplicated().sum())
print("orders-də customers-də olmayan customer_id sətri:",
      (~orders["customer_id"].isin(cust["customer_id"])).sum())
print("\n--- təsadüfi 8 sətir (orders):")
print(orders.sample(8, random_state=1))
