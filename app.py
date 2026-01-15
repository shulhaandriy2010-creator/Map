import streamlit as st
import folium
import json
from streamlit_folium import st_folium

# ---------- CONFIG ----------
st.set_page_config(layout="wide")
st.title("Інтерактивна карта України")

# ---------- UA NAMES (без слова 'область') ----------
UA_NAMES = {
    "UA05": "Вінницька",
    "UA07": "Волинська",
    "UA09": "Луганська",
    "UA12": "Дніпропетровська",
    "UA14": "Донецька",
    "UA18": "Житомирська",
    "UA21": "Закарпатська",
    "UA23": "Запорізька",
    "UA26": "Івано-Франківська",
    "UA30": "Київська",
    "UA32": "м. Київ",
    "UA35": "Кіровоградська",
    "UA40": "м. Севастополь",
    "UA43": "АР Крим",
    "UA46": "Львівська",
    "UA48": "Миколаївська",
    "UA51": "Одеська",
    "UA53": "Полтавська",
    "UA56": "Рівненська",
    "UA59": "Сумська",
    "UA61": "Тернопільська",
    "UA63": "Харківська",
    "UA65": "Херсонська",
    "UA68": "Хмельницька",
    "UA71": "Черкаська",
    "UA74": "Чернігівська",
    "UA77": "Чернівецька"
}

# ---------- LOAD GEOJSON (CACHED) ----------
@st.cache_data
def load_geojson():
    with open("ua1.json", "r", encoding="utf-8") as f:
        return json.load(f)

geojson = load_geojson()
features = geojson["features"]

# ---------- DETECT CODE FIELD ----------
props = features[0]["properties"]
CODE_COL = next(
    (k for k in ["iso_3166_2", "ISO_3166_2", "id", "HASC_1"] if k in props),
    None
)

if not CODE_COL:
    st.error("Не знайдено код області в GeoJSON")
    st.stop()

# ---------- STATE ----------
if "regions" not in st.session_state:
    st.session_state.regions = {
        code: {
            "name": UA_NAMES.get(code, code),
            "note": "",
            "fill": "#74add1",
            "text_color": "#000000"
        }
        for code in UA_NAMES
    }

if "selected" not in st.session_state:
    st.session_state.selected = list(st.session_state.regions.keys())[0]

# ---------- SIDEBAR ----------
st.sidebar.header("Налаштування області")

selected = st.sidebar.selectbox(
    "Область",
    list(st.session_state.regions.keys()),
    format_func=lambda c: st.session_state.regions[c]["name"],
    index=list(st.session_state.regions.keys()).index(st.session_state.selected)
)

st.session_state.selected = selected
region = st.session_state.regions[selected]

region["fill"] = st.sidebar.color_picker("Колір області", region["fill"])
region["text_color"] = st.sidebar.color_picker("Колір тексту", region["text_color"])
region["note"] = st.sidebar.text_input("Додатковий текст", region["note"])

# ---------- MAP ----------
m = folium.Map(location=[49, 31], zoom_start=6, tiles="cartodbpositron")

def style_fn(feature):
    code = feature["properties"].get(CODE_COL)
    r = st.session_state.regions.get(code)
    return {
        "fillColor": r["fill"] if r else "#ccc",
        "color": "black",
        "weight": 1,
        "fillOpacity": 0.85
    }

folium.GeoJson(
    geojson,
    style_function=style_fn,
    highlight_function=lambda _: {"weight": 3}
).add_to(m)

# ---------- LABELS ----------
for f in features:
    code = f["properties"].get(CODE_COL)
    r = st.session_state.regions.get(code)
    if not r:
        continue

    geom = f["geometry"]
    coords = geom["coordinates"][0] if geom["type"] == "Polygon" else geom["coordinates"][0][0]
    lon = sum(p[0] for p in coords) / len(coords)
    lat = sum(p[1] for p in coords) / len(coords)

    folium.Marker(
        [lat, lon],
        icon=folium.DivIcon(
            html=f"""
            <div style="
                font-size:10px;
                text-align:center;
                color:{r['text_color']};
            ">
                <b>{r['name']}</b><br>
                {r['note']}
            </div>
            """
        )
    ).add_to(m)

# ---------- RENDER ----------
result = st_folium(m, width=1200, height=700)

# ---------- CLICK ----------
clicked = result.get("last_clicked_feature")
if clicked:
    code = clicked["properties"].get(CODE_COL)
    if code in st.session_state.regions:
        st.session_state.selected = code
        st.experimental_rerun()

st.caption("⚡ Оптимізовано, можна змінювати колір області та тексту")
