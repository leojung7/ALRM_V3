import pandas as pd

src = r"..\data\raw\TB3MS.csv"
dst = r"..\data\raw\us_3m_tbill.csv"

df = pd.read_csv(src)

df = df.rename(
    columns={
        "observation_date": "date",
        "TB3MS": "rate"
    }
)

# convert percent -> decimal

df["rate"] = (
    df["rate"]
    .astype(float)
    / 100.0
)

df.to_csv(
    dst,
    index=False
)

print(df.head())
print()
print("saved:", dst)
