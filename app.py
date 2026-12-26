import joblib, pandas as pd
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import HTMLResponse

app = FastAPI()
clf = joblib.load("fault_model.pkl")
COLS = ["snr", "attenuation", "speed", "errors", "disconnects"]

CSS = """<style>
*{box-sizing:border-box}
body{margin:0;font-family:system-ui,sans-serif;color:#fff;min-height:100vh;
 background:linear-gradient(160deg,#0f172a,#312e81,#0e7490)}
.wrap{max-width:720px;margin:auto;padding:16px}
h1{font-size:24px;text-align:center}
.box{background:rgba(255,255,255,.1);border-radius:18px;padding:16px;margin:12px 0}
input{width:100%;padding:12px;border:2px dashed #67e8f9;border-radius:12px;color:#fff}
button{width:100%;margin-top:12px;padding:14px;border:0;border-radius:12px;
 font-size:16px;font-weight:bold;color:#fff;
 background:linear-gradient(90deg,#ec4899,#8b5cf6)}
.stats,.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.stat{border-radius:16px;padding:14px 4px;text-align:center;font-size:12px}
.stat b{display:block;font-size:26px}
.grid{margin-top:10px}
.m{background:rgba(0,0,0,.25);border-radius:10px;padding:8px;font-size:11px}
.m b{display:block;font-size:16px}
.tag{float:right;padding:4px 10px;border-radius:20px;font-size:12px;font-weight:bold}
</style>"""

def page(body=""):
    return f"""<meta name="viewport" content="width=device-width, initial-scale=1">
    {CSS}<div class="wrap">
    <h1>📡 Telecom Fault Early Warning</h1>
    <form class="box" action="/predict" method="post" enctype="multipart/form-data">
      <p>📂 Upload line readings (CSV)</p>
      <input type="file" name="file" required>
      <button>🔍 Check Lines</button>
    </form>{body}</div>"""

def stat(value, label, color):
    return f'<div class="stat" style="background:{color}"><b>{value}</b>{label}</div>'

@app.get("/", response_class=HTMLResponse)
def home():
    return page()

@app.post("/predict", response_class=HTMLResponse)
def predict(file: UploadFile = File(...)):
    try:
        d = pd.read_csv(file.file)[["line_id", "day"] + COLS]
        d = d.apply(pd.to_numeric).dropna().sort_values(["line_id", "day"])
        for col in COLS:
            usual = d.groupby("line_id")[col].transform(
                lambda x: x.shift(1).rolling(14, min_periods=5).median())
            d[col + "_change"] = (d[col] - usual).fillna(0)
        d["alert"] = clf.predict(d[[c + "_change" for c in COLS]]) == -1
    except Exception:
        return page('<div class="box">⚠️ Could not read this file.</div>')

    last_day = d.day.max()
    found = sorted(d[d.alert].groupby("line_id"),
                   key=lambda g: len(g[1]), reverse=True)
    cards, high = "", 0
    for line, a in found:
        n = len(a)
        if n >= 4:
            level, color = "HIGH", "#ef4444"
            high += 1
        elif n >= 2:
            level, color = "MEDIUM", "#f59e0b"
        else:
            level, color = "WATCH", "#3b82f6"
        when = "🔴 Active" if a.day.max() >= last_day - 2 else "🕘 Past"
        worst = a.loc[a.errors.idxmax()]
        values = "".join(f'<div class="m">{c}<b>{worst[c]:.1f}</b></div>'
                         for c in COLS)
        cards += f"""<div class="box" style="border-left:8px solid {color}">
        <span class="tag" style="background:{color}">{level}</span>
        <b>Line {int(line)}</b><br>
        <small>{when} · {n} alert days · worst on day {int(worst.day)}</small>
        <div class="grid">{values}</div></div>"""

    stats = ('<div class="stats">'
             + stat(d.line_id.nunique(), "Lines checked", "#0891b2")
             + stat(len(found), "Need checking", "#d97706")
             + stat(high, "High risk", "#dc2626") + "</div>")
    return page(stats + (cards or '<div class="box">✅ All lines healthy</div>'))
