import sys, io, zipfile, urllib.request, pathlib
import pandas as pd
tf = sys.argv[2] if len(sys.argv) > 2 else "4h"
out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
for sym, pair in [("BTCUSDT","BTC_USDT"),("ETHUSDT","ETH_USDT")]:
    frames=[]
    for y in range(2018, 2027):
        for m in range(1, 13):
            if (y, m) > (2026, 11): break
            u=f"https://data.binance.vision/data/spot/monthly/klines/{sym}/{tf}/{sym}-{tf}-{y}-{m:02d}.zip"
            try:
                b=urllib.request.urlopen(u, timeout=60).read()
            except Exception as e:
                print("miss", sym, y, m, e); continue
            z=zipfile.ZipFile(io.BytesIO(b))
            df=pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=range(6), names=["t","open","high","low","close","volume"])
            df=df[pd.to_numeric(df.t, errors="coerce").notna()].astype(float)
            t=df.t.astype("int64"); t=t.where(t<10**14, t//1000)
            df["date"]=pd.to_datetime(t, unit="ms", utc=True)
            frames.append(df[["date","open","high","low","close","volume"]])
    d=pd.concat(frames).drop_duplicates("date").sort_values("date").reset_index(drop=True)
    d.to_feather(out/f"{pair}-{tf}.feather", compression_level=9, compression="lz4")
    gaps=(d.date.diff()>pd.Timedelta(tf.replace("m","min"))).sum()
    print(sym, len(d), d.date.min(), d.date.max(), "gaps", gaps, "neg", (d.volume<0).sum())
