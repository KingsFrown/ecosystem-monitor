"""Streamlit-дашборд.  Запуск: streamlit run ecomonitor/dashboard.py"""
import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st

DB = Path("data/ecomonitor.db")
IMG_DIR = Path("data/images")

st.set_page_config(page_title="EcoMonitor", page_icon="🌿", layout="wide")
st.title("🌿 EcoMonitor — мониторинг экосистемы")

if not DB.exists():
    st.warning("База данных не найдена. Сначала запустите: python -m ecomonitor.pipeline --mock")
    st.stop()


@st.cache_data(ttl=30)
def load(table: str) -> pd.DataFrame:
    with sqlite3.connect(DB) as c:
        return pd.read_sql(f"SELECT * FROM {table}", c)


rec, det, wx, al = (load(t) for t in ("recordings", "detections", "weather", "alerts"))

# --- Сводные показатели ---
c1, c2, c3, c4 = st.columns(4)
c1.metric("Записей обработано", len(rec))
c2.metric("Детекций", len(det))
c3.metric("Критических оповещений", int((al.level == "critical").sum()) if len(al) else 0)
c4.metric("Средн. число видов (звук)",
          f"{rec[rec.kind == 'audio'].richness.mean():.1f}" if (rec.kind == "audio").any() else "—")

# --- Оповещения ---
st.subheader("🚨 Оповещения")
if len(al):
    st.dataframe(al.sort_values("ts", ascending=False)[["ts", "level", "rule", "message", "file"]],
                 use_container_width=True, hide_index=True)
else:
    st.success("Оповещений нет")

left, right = st.columns(2)
with left:
    st.subheader("🐦 Видовое богатство (звук)")
    a = rec[rec.kind == "audio"].sort_values("ts")
    if len(a):
        st.line_chart(a.set_index("ts")["richness"])
    st.subheader("Что слышно чаще всего")
    f = det[(det.kind == "audio") & (det.category == "fauna")]
    if len(f):
        st.bar_chart(f.groupby("label").size().sort_values(ascending=False).head(10))
with right:
    st.subheader("🌡️ Погода и воздух")
    if len(wx):
        w = wx.sort_values("ts").set_index("ts")
        st.line_chart(w[["temp", "humidity"]])
        st.line_chart(w[["pm25", "pm10"]])
    else:
        st.info("Данных о погоде пока нет")

# --- Изображения ---
st.subheader("📷 Последние снимки и предсказания")
imgs = det[det.kind == "image"].sort_values("score", ascending=False).drop_duplicates("file").head(6)
cols = st.columns(max(len(imgs), 1))
for col, (_, r) in zip(cols, imgs.iterrows()):
    paths = list(IMG_DIR.rglob(r.file))
    if paths:
        col.image(str(paths[0]), caption=f"{r.label} ({r.score:.0%}) · {r.category}")
