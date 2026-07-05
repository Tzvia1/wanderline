"""
Wanderline — Walking-Tour Guide, Streamlit UI
=============================================

Same logic as before (address -> interests -> narrated tour -> route map),
restyled to match the Wanderline design: dark navy, lime accent, interest
chips, numbered stops, dark map.

Run it from the repo root:
    streamlit run app.py

Develop the whole UI with NO agent and NO API key:
    USE_FAKE_AGENT=1 streamlit run app.py      (macOS / Linux)
    set USE_FAKE_AGENT=1 && streamlit run app.py   (Windows cmd)
"""
import os

import streamlit as st

# Streamlit Cloud only exposes secrets via st.secrets, not os.environ, but
# agent.py reads the key with os.getenv() (for local .env compatibility).
# Bridge the two so the same code works in both places.
try:
    if "OPENAI_API_KEY" in st.secrets:
        os.environ.setdefault("OPENAI_API_KEY", st.secrets["OPENAI_API_KEY"])
except Exception:
    pass  # no secrets.toml locally — .env / env vars still work

from models.contracts import INTERESTS, minutes_to_stops
from app_logic import compose_note, fake_agent, parse_tour, valid_coord

# ---------------------------------------------------------------------------
# Agent wiring
# ---------------------------------------------------------------------------
USE_FAKE_AGENT = os.getenv("USE_FAKE_AGENT", "0").lower() in ("1", "true", "yes")


def call_agent(location, interests, note=""):
    """Build a tour. Uses the fake agent or the real one based on the flag.

    Identical requests are cached for the session, so re-building or refining
    the same address+interests+note returns instantly instead of re-calling
    the (slow) agent.
    """
    key = (location.strip().lower(), tuple(sorted(interests)), (note or "").strip())
    cache = st.session_state.get("tour_cache")
    if cache is not None and key in cache:
        return cache[key]

    if USE_FAKE_AGENT:
        result = fake_agent(location, interests, note)
    else:
        # Imported lazily so the UI still loads if the agent deps aren't installed.
        from agent.agent import run_agent
        result = parse_tour(run_agent(location, interests, note))

    if cache is not None and result and result.get("stops"):
        cache[key] = result
    return result


# ---------------------------------------------------------------------------
# Page config + Wanderline design system
# ---------------------------------------------------------------------------
st.set_page_config(page_title="Wanderline", page_icon="🥾", layout="wide")

LIME = "#B7F04D"
BG = "#0A0F1A"
CARD = "#111A2B"
BORDER = "rgba(255,255,255,0.09)"
MUTED = "#8B96A8"

st.markdown(f"""
<style>
/* ---------- base ---------- */
.stApp {{ background: {BG}; }}
.block-container {{ max-width: 1150px; padding-top: 2.2rem; }}
h1, h2, h3 {{ color: #F2F6FC !important; }}

/* ---------- Wanderline header ---------- */
.wl-brand {{
    display: flex; align-items: center; gap: 0.55rem;
    font-weight: 800; font-size: 1.15rem; letter-spacing: 0.01em; color: #F2F6FC;
}}
.wl-dot {{
    width: 12px; height: 12px; border-radius: 50%;
    background: {LIME}; box-shadow: 0 0 12px {LIME};
}}
.wl-tag {{ color: {MUTED}; font-size: 0.85rem; margin-left: 0.4rem; }}

.wl-hero {{
    font-family: Georgia, 'Times New Roman', serif;
    font-size: 2.6rem; line-height: 1.15; color: #F2F6FC;
    margin: 1.6rem 0 0.4rem;
}}
.wl-hero em {{ color: {LIME}; font-style: italic; }}
.wl-sub {{ color: {MUTED}; font-size: 1.02rem; margin-bottom: 1.6rem; }}

.wl-label {{
    color: {MUTED}; font-size: 0.75rem; font-weight: 700;
    letter-spacing: 0.12em; text-transform: uppercase; margin: 1.1rem 0 0.35rem;
}}

/* ---------- inputs ---------- */
.stTextInput input, .stTextArea textarea {{
    background: {CARD} !important; border: 1px solid {BORDER} !important;
    border-radius: 12px !important; color: #F2F6FC !important;
}}
.stTextInput input:focus, .stTextArea textarea:focus {{
    border-color: {LIME} !important; box-shadow: 0 0 0 1px {LIME} !important;
}}

/* ---------- interest chips ----------
   Unselected chips are secondary buttons; selected chips are primary,
   so state is styled via the button kind. */
div[data-testid="stHorizontalBlock"] .stButton > button,
.stButton > button {{
    border-radius: 999px; font-weight: 600; font-size: 0.9rem;
    padding: 0.35rem 0.5rem; transition: all 0.12s ease;
}}
.stButton > button[kind="secondary"] {{
    background: transparent; color: #CBD5E1; border: 1px solid {BORDER};
}}
.stButton > button[kind="secondary"]:hover {{
    border-color: {LIME}; color: {LIME};
}}
.stButton > button[kind="primary"] {{
    background: {LIME}; color: #0A0F1A; border: 1px solid {LIME};
}}
.stButton > button[kind="primary"]:hover {{ filter: brightness(1.08); }}

/* ---------- the big Build / Refine buttons ---------- */
.st-key-build_btn .stButton > button,
.st-key-refine_btn .stButton > button {{
    border-radius: 12px; font-weight: 800; font-size: 1rem;
    padding: 0.65rem 1.4rem; width: 100%;
    background: {LIME}; color: #0A0F1A; border: none;
    box-shadow: 0 6px 24px rgba(183, 240, 77, 0.25);
}}

/* ---------- itinerary cards ---------- */
.wl-stop {{
    background: {CARD}; border: 1px solid {BORDER}; border-radius: 16px;
    padding: 1rem 1.1rem; margin-bottom: 0.7rem;
}}
.wl-stop-head {{ display: flex; align-items: center; gap: 0.7rem; }}
.wl-num {{
    min-width: 28px; height: 28px; border-radius: 50%;
    background: {LIME}; color: #0A0F1A; font-weight: 800; font-size: 0.9rem;
    display: flex; align-items: center; justify-content: center;
}}
.wl-stop-name {{ font-weight: 700; color: #F2F6FC; font-size: 1.02rem; }}
.wl-cat {{
    margin-left: auto; font-size: 0.7rem; font-weight: 700;
    letter-spacing: 0.08em; text-transform: uppercase;
    color: {LIME}; border: 1px solid rgba(183,240,77,0.4);
    padding: 0.15rem 0.55rem; border-radius: 999px;
}}
.wl-narration {{ color: #C4CDDA; font-size: 0.93rem; margin: 0.55rem 0 0 2.45rem; line-height: 1.5; }}
.wl-meta {{ color: {MUTED}; font-size: 0.85rem; margin-bottom: 0.9rem; }}
.wl-intro {{
    font-family: Georgia, serif; font-style: italic;
    color: #DCE4EE; font-size: 1.05rem; margin-bottom: 1rem;
}}

/* map card */
iframe {{ border-radius: 16px; border: 1px solid {BORDER}; }}

/* hide streamlit chrome for a cleaner product feel */
#MainMenu, footer {{ visibility: hidden; }}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.markdown(
    '<div class="wl-brand"><div class="wl-dot"></div>Wanderline'
    '<span class="wl-tag">Powered by AI · Real streets</span></div>',
    unsafe_allow_html=True,
)

if USE_FAKE_AGENT:
    st.info("Demo mode — using the built-in sample tour (no API key needed).", icon="🧪")

if "interests" not in st.session_state:
    st.session_state.interests = set()
if "tour" not in st.session_state:
    st.session_state.tour = None
if "last_address" not in st.session_state:
    st.session_state.last_address = ""
if "last_duration" not in st.session_state:
    st.session_state.last_duration = None
if "tour_cache" not in st.session_state:
    st.session_state.tour_cache = {}

# ---------------------------------------------------------------------------
# Hero + inputs
# ---------------------------------------------------------------------------
st.markdown(
    '<div class="wl-hero">Let\'s build <em>your walk</em>.</div>'
    '<div class="wl-sub">Three quick choices and you\'re off — a narrated, '
    'walkable tour of real places, plotted stop by stop on a live map.</div>',
    unsafe_allow_html=True,
)

st.markdown('<div class="wl-label">Starting address</div>', unsafe_allow_html=True)
address = st.text_input(
    "Starting address", placeholder="e.g. Allenby 29, Tel Aviv — anywhere in the world",
    label_visibility="collapsed",
)

st.markdown('<div class="wl-label">Interests · pick a few — the more specific, '
            'the better the walk</div>', unsafe_allow_html=True)
cols = st.columns(8)
for i, interest in enumerate(INTERESTS):
    selected = interest in st.session_state.interests
    if cols[i % 8].button(
        interest.capitalize(),
        key=f"btn_{interest}",
        use_container_width=True,
        type="primary" if selected else "secondary",
    ):
        # Streamlit reruns the script on every click, so we toggle in state.
        st.session_state.interests.discard(interest) if selected \
            else st.session_state.interests.add(interest)
        st.rerun()

st.markdown('<div class="wl-label">How long do you want to walk?</div>',
            unsafe_allow_html=True)
duration = st.slider(
    "Tour duration (minutes)",
    min_value=15, max_value=180, value=60, step=15,
    key="duration", label_visibility="collapsed",
)
st.caption(f"🕒 {duration} min · about {minutes_to_stops(duration)} stops")

st.markdown('<div class="wl-label">Special requests · optional</div>',
            unsafe_allow_html=True)
special = st.text_input(
    "Special requests", placeholder="e.g. 'end near the beach', 'kid-friendly', 'skip museums'",
    label_visibility="collapsed",
)

# ---------------------------------------------------------------------------
# Build the tour
# ---------------------------------------------------------------------------
build_col, _ = st.columns([1, 2])
with build_col:
    with st.container(key="build_btn"):
        build_clicked = st.button("Plan my walk →", type="primary")

if build_clicked:
    interests = sorted(st.session_state.interests)

    # Tzvia's guard — validate BEFORE calling the agent.
    from tools import validate_request
    ok, msg = validate_request(address, interests)
    if not ok:
        st.warning(msg)
    else:
        with st.spinner("Plotting your walk — finding real places nearby..."):
            try:
                tour = call_agent(address, interests, compose_note(duration, special))
            except Exception:
                tour = None
            if tour and tour.get("stops"):
                st.session_state.tour = tour
                st.session_state.last_address = address
                st.session_state.last_duration = duration
            elif tour is not None:
                # Agent returned a polite "no tour" payload (bad address / no
                # results / API down). Show its message instead of a crash.
                st.session_state.tour = None
                st.warning(tour.get("intro",
                           "Couldn't build a tour. Try a more central address "
                           "or wider interests."))
            else:
                st.session_state.tour = None
                st.error("Sorry — couldn't build a tour. Please try again.")

# ---------------------------------------------------------------------------
# Render itinerary + map (side by side, like the design)
# ---------------------------------------------------------------------------
tour = st.session_state.tour
if tour:
    st.markdown("---")
    left, right = st.columns([1, 1], gap="large")

    with left:
        st.markdown('<div class="wl-label">Your walk</div>', unsafe_allow_html=True)
        n_stops = len(tour.get("stops", []))
        if st.session_state.last_duration:
            st.markdown(
                f'<div class="wl-meta">🕒 ~{st.session_state.last_duration} min '
                f'· {n_stops} stops · {st.session_state.last_address}</div>',
                unsafe_allow_html=True,
            )
        if tour.get("intro"):
            st.markdown(f'<div class="wl-intro">{tour["intro"]}</div>',
                        unsafe_allow_html=True)

        for n, stop in enumerate(tour.get("stops", []), 1):
            name = stop.get("name", "?")
            cat = (stop.get("category") or "").capitalize()
            narration = stop.get("narration", "")
            st.markdown(f"""
<div class="wl-stop">
  <div class="wl-stop-head">
    <div class="wl-num">{n}</div>
    <div class="wl-stop-name">{name}</div>
    <div class="wl-cat">{cat}</div>
  </div>
  {f'<div class="wl-narration">{narration}</div>' if narration else ''}
</div>""", unsafe_allow_html=True)

    with right:
        st.markdown('<div class="wl-label">Live map</div>', unsafe_allow_html=True)
        mappable = [s for s in tour.get("stops", []) if valid_coord(s)]
        if mappable:
            try:
                import folium
                from streamlit_folium import st_folium

                center = [float(mappable[0]["lat"]), float(mappable[0]["lon"])]
                fmap = folium.Map(location=center, zoom_start=15,
                                  tiles="CartoDB dark_matter")

                coords = []
                for n, stop in enumerate(mappable, 1):
                    lat, lon = float(stop["lat"]), float(stop["lon"])
                    coords.append((lat, lon))
                    folium.Marker(
                        [lat, lon],
                        tooltip=f"{n}. {stop.get('name', '')}",
                        popup=f"{n}. {stop.get('name', '')}",
                        icon=folium.DivIcon(html=f"""
<div style="background:{LIME};color:#0A0F1A;width:26px;height:26px;
border-radius:50%;display:flex;align-items:center;justify-content:center;
font-weight:800;font-size:13px;border:2px solid #0A0F1A;
box-shadow:0 0 10px rgba(183,240,77,0.6);">{n}</div>"""),
                    ).add_to(fmap)

                folium.PolyLine(coords, weight=4, opacity=0.9,
                                color=LIME, dash_array="1, 8").add_to(fmap)
                st_folium(fmap, use_container_width=True, height=520)
            except ModuleNotFoundError:
                # Zero-styling fallback: plain pins. Keep the demo alive if
                # folium isn't installed.
                import pandas as pd
                st.map(pd.DataFrame(
                    [{"lat": float(s["lat"]), "lon": float(s["lon"])} for s in mappable]
                ))

    # ---- refine ------------------------------------------------------------
    st.markdown('<div class="wl-label">Refine your walk</div>', unsafe_allow_html=True)
    rc1, rc2 = st.columns([3, 1])
    with rc1:
        note = st.text_input(
            "Refine", placeholder="e.g. 'shorter', 'more cafes', 'skip museums'",
            label_visibility="collapsed",
        )
    with rc2:
        with st.container(key="refine_btn"):
            refine_clicked = st.button("Refine →", type="primary")
    if refine_clicked and note:
        with st.spinner("Rebuilding your walk..."):
            try:
                refined = call_agent(
                    st.session_state.last_address or address,
                    sorted(st.session_state.interests),
                    compose_note(st.session_state.last_duration or duration, note),
                )
            except Exception:
                refined = None
            if refined and refined.get("stops"):
                st.session_state.tour = refined
                st.rerun()
            else:
                st.warning("Couldn't refine that — keeping your current walk.")
else:
    st.caption("No sign-up · Works anywhere in the world")
