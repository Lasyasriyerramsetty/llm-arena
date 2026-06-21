import html
import threading
import time

import streamlit as st

from main import MODELS, PRICES, ask

DEFAULT_PROMPT = "What are the main benefits of using an API gateway in a microservices architecture?"

if "running" not in st.session_state:
    st.session_state["running"] = False
if "results" not in st.session_state:
    st.session_state["results"] = []
if "selected_models" not in st.session_state:
    st.session_state["selected_models"] = MODELS.copy()
if "prompt_text" not in st.session_state:
    st.session_state["prompt_text"] = DEFAULT_PROMPT

st.set_page_config(
    page_title="NeuralBench — LLM Arena",
    layout="wide",
    page_icon="⚡",
)

st.markdown(r"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500;700&display=swap');
:root {
    --bg: #02060d;
    --surface: rgba(15, 23, 42, 0.94);
    --panel: rgba(255,255,255,0.04);
    --border: rgba(255,255,255,0.08);
    --text: #eef2ff;
    --muted: #94a3b8;
    --accent: #8b5cf6;
    --accent-soft: rgba(139,92,246,0.18);
    --success: #22c55e;
    --info: #06b6d4;
    --warn: #f59e0b;
}
* { box-sizing: border-box; }
html, body, [data-testid="stAppViewContainer"] {
    background: radial-gradient(circle at top left, rgba(99,102,241,0.14), transparent 30%),
                radial-gradient(circle at bottom right, rgba(6,182,212,0.10), transparent 26%),
                var(--bg) !important;
    color: var(--text);
}
.stApp { font-family: 'Inter', sans-serif; color: var(--text); }
.main .block-container { padding: 1.5rem 1.75rem 2rem !important; max-width: 1600px; }
.nb-topbar { display: grid; grid-template-columns: auto 1fr auto; gap: 1rem; align-items: center; padding: 0.9rem 0 1.3rem; border-bottom: 1px solid rgba(255,255,255,0.08); margin-bottom: 1.8rem; }
.nb-brand { display: flex; align-items: center; gap: 1rem; }
.nb-mark { width: 50px; height: 50px; border-radius: 16px; background: linear-gradient(135deg, rgba(99,102,241,0.9), rgba(6,182,212,0.9)); display: grid; place-items: center; color: white; font-size: 1.2rem; box-shadow: 0 0 30px rgba(99,102,241,0.22); }
.nb-brand-title { display: flex; flex-direction: column; gap: 0.08rem; }
.nb-brand-title .title { font-size: 1.4rem; font-weight: 800; letter-spacing: -0.04em; }
.nb-brand-title .subtitle { color: var(--muted); font-size: 0.82rem; text-transform: uppercase; letter-spacing: 0.12em; }
.nb-pill-row { display: flex; flex-wrap: wrap; gap: 0.55rem; justify-content: center; }
.nb-pill { padding: 0.55rem 0.95rem; border-radius: 999px; background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.08); color: var(--muted); font-size: 0.78rem; letter-spacing: 0.04em; }
.nb-pill.active { border-color: rgba(99,102,241,0.36); color: white; background: rgba(99,102,241,0.16); }
.nb-status { display: inline-flex; align-items: center; gap: 0.55rem; padding: 0.65rem 1rem; border-radius: 999px; background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.08); color: var(--text); font-size: 0.9rem; }
.nb-dot { width: 9px; height: 9px; border-radius: 999px; background: var(--success); box-shadow: 0 0 12px rgba(34,197,94,0.4); }
.nb-hero { padding: 2rem 1.7rem; border-radius: 32px; background: linear-gradient(180deg, rgba(32, 39, 66, 0.98), rgba(12, 16, 35, 0.95)); border: 1px solid rgba(99,102,241,0.18); box-shadow: 0 24px 80px rgba(6,182,212,0.08); margin-bottom: 2rem; position: relative; overflow: hidden; }
.nb-hero::before { content: ''; position: absolute; inset: 0; background: radial-gradient(circle at top left, rgba(99,102,241,0.18), transparent 24%), radial-gradient(circle at right center, rgba(6,182,212,0.12), transparent 18%); pointer-events: none; }
.nb-hero h1 { margin: 0; position: relative; z-index: 1; font-size: clamp(2.8rem, 4vw, 4.8rem); line-height: 0.95; letter-spacing: -0.06em; background: linear-gradient(90deg, #eef2ff, #a78bfa, #38bdf8); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
.nb-hero p { margin: 1rem 0 1.3rem; color: rgba(255,255,255,0.82); font-size: 1rem; max-width: 780px; line-height: 1.75; position: relative; z-index: 1; }
.nb-tags { display: flex; flex-wrap: wrap; gap: 0.75rem; position: relative; z-index: 1; }
.nb-tag { padding: 0.55rem 0.95rem; border-radius: 999px; background: rgba(255,255,255,0.08); border: 1px solid rgba(255,255,255,0.12); color: var(--text); font-size: 0.84rem; }
.nb-panel { border-radius: 26px; border: 1px solid rgba(99,102,241,0.20); background: linear-gradient(180deg, rgba(10, 15, 32, 0.95), rgba(8, 12, 24, 0.94)); backdrop-filter: blur(18px); padding: 28px; box-shadow: 0 20px 60px rgba(0,0,0,0.18); }
.nb-panel-label { color: var(--muted); font-size: 0.72rem; letter-spacing: 0.12em; text-transform: uppercase; margin-bottom: 0.9rem; display: inline-flex; align-items: center; gap: 0.55rem; }
.nb-panel-title { font-size: 1.15rem; font-weight: 700; margin-bottom: 0.35rem; }
.nb-panel-desc { color: rgba(238,242,255,0.88); line-height: 1.8; margin-bottom: 1.4rem; }
.stTextArea textarea, .stTextArea div[role='textbox'], textarea[role='textbox'], textarea, .stTextInput input, input[type='text'], .stMultiSelect > div > div {
    border-radius: 18px !important;
    border: 1px solid rgba(99,102,241,0.45) !important;
    background: rgba(8, 12, 24, 0.98) !important;
    color: #f8fafc !important;
}
.stTextArea textarea::placeholder, .stTextArea div[role='textbox']::placeholder, textarea[role='textbox']::placeholder, textarea::placeholder, .stTextInput input::placeholder, input[type='text']::placeholder {
    color: rgba(238,242,255,0.78) !important;
}
.stTextArea textarea::-webkit-input-placeholder, .stTextArea div[role='textbox']::-webkit-input-placeholder, textarea[role='textbox']::-webkit-input-placeholder, textarea::-webkit-input-placeholder, .stTextInput input::-webkit-input-placeholder, input[type='text']::-webkit-input-placeholder {
    color: rgba(238,242,255,0.78) !important;
}
.stTextArea textarea:-ms-input-placeholder, .stTextArea div[role='textbox']:-ms-input-placeholder, textarea[role='textbox']:-ms-input-placeholder, textarea:-ms-input-placeholder, .stTextInput input:-ms-input-placeholder, input[type='text']:-ms-input-placeholder {
    color: rgba(238,242,255,0.78) !important;
}
.stTextArea textarea:focus, .stTextArea div[role='textbox']:focus, textarea[role='textbox']:focus, textarea:focus, .stTextInput input:focus, input[type='text']:focus, .stMultiSelect > div > div:focus-within {
    box-shadow: 0 0 0 4px rgba(99,102,241,0.30) !important;
    border-color: rgba(99,102,241,0.75) !important;
}
.stTextArea textarea,
.stTextArea div[role='textbox'],
textarea[role='textbox'],
textarea {
    min-height: 260px !important;
    padding: 1rem !important;
}
.stExpander, .stExpanderHeader, .stExpanderContent, .st-expander, .st-expander-header, .st-expander-content {
    background: rgba(8, 12, 24, 0.96) !important;
    border: 1px solid rgba(99,102,241,0.18) !important;
    color: #eef2ff !important;
}
.stExpanderHeader, .st-expander-header {
    border-radius: 16px !important;
    padding: 0.9rem 1rem !important;
}
.stExpanderContent, .st-expander-content {
    border-radius: 0 0 16px 16px !important;
}
.stButton > button { width: 100% !important; border-radius: 18px !important; padding: 1rem 1.4rem !important; font-weight: 700 !important; background: linear-gradient(135deg, #8b5cf6 0%, #06b6d4 100%) !important; color: white !important; box-shadow: 0 18px 42px rgba(99,102,241,0.34) !important; transition: transform 0.18s ease, box-shadow 0.18s ease !important; }
.stButton > button:hover:not(:disabled) { transform: translateY(-2px) !important; }
.nb-model-grid { display: grid; gap: 0.9rem; margin-bottom: 1.2rem; }
.nb-model-item { display: grid; grid-template-columns: auto 1fr auto; align-items: center; gap: 0.9rem; padding: 1rem; border-radius: 18px; background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.08); }
.nb-model-icon { width: 38px; height: 38px; border-radius: 14px; display: grid; place-items: center; font-weight: 700; color: white; }
.nb-model-name { font-weight: 600; color: var(--text); }
.nb-model-tag { font-size: 0.72rem; padding: 0.32rem 0.75rem; border-radius: 999px; text-transform: uppercase; letter-spacing: 0.08em; font-weight: 700; }
.free-tag { background: rgba(34,197,94,0.18); color: #86efac; }
.paid-tag { background: rgba(99,102,241,0.18); color: #c7d2fe; }
.nb-summary-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 1rem; margin: 1.2rem 0 1.4rem; }
.nb-summary-card { padding: 1.25rem 1.35rem; border-radius: 20px; background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.08); }
.nb-summary-card strong { display: block; font-size: 1.9rem; margin-bottom: 0.4rem; }
.nb-summary-card span { color: var(--muted); font-size: 0.88rem; }
.result-outer { border-radius: 24px; background: linear-gradient(180deg, rgba(10,15,32,0.98), rgba(7,12,24,0.96)); border: 1px solid rgba(99,102,241,0.18); display: flex; flex-direction: column; min-height: 100%; box-shadow: 0 24px 60px rgba(0,0,0,0.18); }
.result-header { padding: 22px 24px 18px; border-bottom: 1px solid rgba(255,255,255,0.08); }
.result-provider-row { display: flex; align-items: center; gap: 0.85rem; margin-bottom: 0.45rem; }
.result-provider-name { font-size: 0.75rem; letter-spacing: 0.12em; text-transform: uppercase; color: var(--muted); font-weight: 700; }
.result-model-name { font-size: 1rem; font-weight: 700; color: #eef2ff; }
.result-badges { display: flex; flex-wrap: wrap; gap: 0.45rem; margin-top: 0.8rem; }
.result-badge { padding: 0.36rem 0.64rem; border-radius: 999px; font-size: 0.72rem; font-weight: 700; letter-spacing: 0.06em; }
.badge-live { background: rgba(34,197,94,0.18); color: #86efac; border: 1px solid rgba(34,197,94,0.24); }
.badge-error { background: rgba(244,63,94,0.14); color: #fecaca; border: 1px solid rgba(244,63,94,0.22); }
.badge-loading { background: rgba(99,102,241,0.18); color: #c7d2fe; border: 1px solid rgba(99,102,241,0.26); }
.badge-speed { background: rgba(6,182,212,0.18); color: #7dd3fc; border: 1px solid rgba(6,182,212,0.24); }
.badge-cost { background: rgba(34,197,94,0.18); color: #86efac; border: 1px solid rgba(34,197,94,0.24); }
.badge-best { background: rgba(245,158,11,0.16); color: #fde68a; border: 1px solid rgba(245,158,11,0.24); }
.result-body { padding: 20px 24px; color: #eff4ff; line-height: 1.85; min-height: 220px; white-space: pre-wrap; }
.result-body.error-body { color: #fecaca; font-family: 'JetBrains Mono', monospace; }
.result-metrics { padding: 18px 24px 24px; border-top: 1px dashed rgba(99,102,241,0.18); display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1rem; }
.stat-box { padding: 0.95rem 1rem; border-radius: 16px; background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.07); }
.stat-label { color: var(--muted); font-size: 0.72rem; letter-spacing: 0.08em; text-transform: uppercase; margin-bottom: 0.35rem; }
.stat-value { font-size: 0.98rem; font-weight: 700; color: white; font-family: 'JetBrains Mono', monospace; }
.stat-value.accent { color: #38bdf8; }
.stat-value.success { color: #22c55e; }
.bar-track { width: 100%; height: 10px; border-radius: 999px; background: rgba(255,255,255,0.06); overflow: hidden; margin-top: 0.8rem; }
.bar-fill { height: 100%; border-radius: 999px; }
.loading-outer { border-radius: 24px; background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.08); min-height: 330px; display: flex; flex-direction: column; }
.loading-header { padding: 18px 22px 14px; border-bottom: 1px solid rgba(255,255,255,0.08); }
.loading-spinner-wrap { display: flex; flex-direction: column; align-items: center; justify-content: center; min-height: 240px; gap: 1rem; }
.nb-spinner { width: 42px; height: 42px; border: 4px solid rgba(255,255,255,0.12); border-top-color: #8b5cf6; border-radius: 50%; animation: spin 0.8s linear infinite; }
@keyframes spin { to { transform: rotate(360deg); } }
.empty-state { border-radius: 24px; background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.08); padding: 2rem; text-align: center; display: grid; place-items: center; gap: 0.8rem; }
.empty-title { font-size: 1.18rem; font-weight: 700; color: white; }
.empty-desc { color: var(--muted); line-height: 1.7; max-width: 440px; }
.nb-footer { display: flex; flex-wrap: wrap; gap: 0.8rem; justify-content: space-between; margin-top: 2rem; color: var(--muted); font-size: 0.9rem; }
label[data-testid="stWidgetLabel"] { color: var(--muted) !important; }
</style>
""", unsafe_allow_html=True)

PROVIDER_META = {
    "openai": {"icon": "✦", "color": "#10a37f", "bg": "rgba(16,163,127,0.24)"},
    "anthropic": {"icon": "◈", "color": "#d97706", "bg": "rgba(217,119,6,0.22)"},
    "meta-llama": {"icon": "▲", "color": "#0ea5e9", "bg": "rgba(14,165,233,0.22)"},
    "google": {"icon": "◉", "color": "#4285f4", "bg": "rgba(66,133,244,0.18)"},
    "qwen": {"icon": "◆", "color": "#8b5cf6", "bg": "rgba(139,92,246,0.18)"},
    "mistralai": {"icon": "◈", "color": "#ef4444", "bg": "rgba(239,68,68,0.22)"},
    "openrouter": {"icon": "⬡", "color": "#6366f1", "bg": "rgba(99,102,241,0.22)"},
    "poolside": {"icon": "◇", "color": "#06b6d4", "bg": "rgba(6,182,212,0.18)"},
}
DEFAULT_META = {"icon": "○", "color": "#6b7280", "bg": "rgba(107,114,128,0.18)"}

def get_provider_meta(model_id):
    provider = model_id.split("/")[0]
    return PROVIDER_META.get(provider, DEFAULT_META)

def model_short_name(model_id):
    return model_id.split("/")[-1]

def format_cost(cost):
    return f"${cost:.6f}" if cost is not None else "—"

def render_bar(percentage, color):
    width = max(6, min(100, int(percentage)))
    return f'<div class="bar-track"><div class="bar-fill" style="width:{width}%;background:{color};"></div></div>'

def render_loading_card(model_id):
    pm = get_provider_meta(model_id)
    provider = model_id.split("/")[0].upper()
    short = model_short_name(model_id)
    return f"""
<div class="loading-outer">
  <div class="loading-header">
    <div class="result-provider-row">
      <div class="result-provider-icon" style="background:{pm['bg']};color:{pm['color']}">{pm['icon']}</div>
      <span class="result-provider-name">{html.escape(provider)}</span>
    </div>
    <div class="result-model-name">{html.escape(short)}</div>
    <div class="result-badges"><span class="result-badge badge-loading">Loading</span></div>
  </div>
  <div class="loading-spinner-wrap">
    <div class="nb-spinner"></div>
    <div style="color: #cbd5e1;">Preparing the arena…</div>
  </div>
</div>
"""

def render_result_card(result, fastest_model, cheapest_model, max_latency, max_cost):
    pm = get_provider_meta(result["model"])
    provider = result["model"].split("/")[0].upper()
    short = model_short_name(result["model"])
    error = result.get("error")
    is_fastest = result["model"] == fastest_model
    is_cheapest = result["model"] == cheapest_model
    badges = []
    if error:
        badges.append('<span class="result-badge badge-error">✕ Error</span>')
    else:
        badges.append('<span class="result-badge badge-live">✓ Live</span>')
        if is_fastest:
            badges.append('<span class="result-badge badge-speed">⚡ Fastest</span>')
        if is_cheapest:
            badges.append('<span class="result-badge badge-cost">💰 Cheapest</span>')
        if is_fastest and is_cheapest:
            badges.append('<span class="result-badge badge-best">★ Best overall</span>')
    badge_html = "".join(badges)

    answer = result.get("answer") or "No answer returned."
    preview = answer if len(answer) < 320 else answer[:320].rstrip() + "…"
    latency_text = f"{result['latency']:.2f}s" if result.get("latency") is not None else "—"
    cost_text = format_cost(result.get("cost"))
    input_tokens = str(result.get("input_tokens", "—"))
    output_tokens = str(result.get("output_tokens", "—"))
    latency_pct = 0 if max_latency <= 0 else ((result.get("latency") or 0) / max_latency) * 100
    cost_pct = 0 if max_cost <= 0 else ((result.get("cost") or 0) / max_cost) * 100

    metrics_html = ""
    if not error:
        metrics_html = f"""
<div class="result-metrics">
  <div class="stat-box">
    <div class="stat-label">Latency</div>
    <div class="stat-value {'accent' if is_fastest else ''}">{latency_text}</div>
    {render_bar(latency_pct, '#38bdf8')}
  </div>
  <div class="stat-box">
    <div class="stat-label">Cost</div>
    <div class="stat-value {'success' if is_cheapest else ''}">{cost_text}</div>
    {render_bar(cost_pct, '#22c55e')}
  </div>
  <div class="stat-box">
    <div class="stat-label">Input tokens</div>
    <div class="stat-value">{input_tokens}</div>
  </div>
  <div class="stat-box">
    <div class="stat-label">Output tokens</div>
    <div class="stat-value">{output_tokens}</div>
  </div>
</div>
"""

    body_class = "result-body error-body" if error else "result-body"
    body_text = html.escape(error if error else preview)
    return f"""
<div class="result-outer">
  <div class="result-header">
    <div class="result-provider-row">
      <div class="result-provider-icon" style="background:{pm['bg']};color:{pm['color']}">{pm['icon']}</div>
      <span class="result-provider-name">{html.escape(provider)}</span>
    </div>
    <div class="result-model-name">{html.escape(short)}</div>
    <div class="result-badges">{badge_html}</div>
  </div>
  <div class="{body_class}">{body_text}</div>
  {metrics_html}
</div>
"""

def render_summary(results):
    complete = [r for r in results if not r.get("error") and r.get("latency") is not None and r.get("cost") is not None]
    if not complete:
        return None
    avg_latency = sum(r["latency"] for r in complete) / len(complete)
    total_cost = sum(r["cost"] for r in complete)
    fastest = min(complete, key=lambda r: r["latency"])["model"]
    cheapest = min(complete, key=lambda r: r["cost"])["model"]
    return {"avg_latency": avg_latency, "total_cost": total_cost, "fastest": fastest, "cheapest": cheapest}

def render_comparison_summary(results):
    complete = [r for r in results if not r.get("error") and r.get("latency") is not None and r.get("cost") is not None and r.get("input_tokens") is not None and r.get("output_tokens") is not None]
    if not complete:
        return None

    fastest = min(complete, key=lambda r: r["latency"])["model"]
    cheapest = min(complete, key=lambda r: r["cost"])["model"]
    smallest_input = min(complete, key=lambda r: r["input_tokens"])["model"]
    smallest_output = min(complete, key=lambda r: r["output_tokens"])["model"]

    max_latency = max(r["latency"] for r in complete)
    max_cost = max(r["cost"] for r in complete)
    max_input = max(r["input_tokens"] for r in complete)
    max_output = max(r["output_tokens"] for r in complete)

    scored = []
    for r in complete:
        latency_score = r["latency"] / max_latency if max_latency else 0
        cost_score = r["cost"] / max_cost if max_cost else 0
        input_score = r["input_tokens"] / max_input if max_input else 0
        output_score = r["output_tokens"] / max_output if max_output else 0
        score = latency_score + cost_score + input_score + output_score
        scored.append({
            "model": r["model"],
            "score": score,
            "latency": r["latency"],
            "cost": r["cost"],
            "input_tokens": r["input_tokens"],
            "output_tokens": r["output_tokens"],
        })

    best = min(scored, key=lambda x: x["score"])
    return {
        "fastest": fastest,
        "cheapest": cheapest,
        "smallest_input": smallest_input,
        "smallest_output": smallest_output,
        "best": best["model"],
        "best_details": best,
    }

st.markdown(r"""
<div class="nb-topbar">
  <div class="nb-brand">
    <div class="nb-mark">⚡</div>
    <div class="nb-brand-title">
      <span class="title">NeuralBench</span>
      <span class="subtitle">LLM Arena Dashboard</span>
    </div>
  </div>
  <div class="nb-pill-row">
    <span class="nb-pill active">Arena</span>
    <span class="nb-pill">Benchmark</span>
    <span class="nb-pill">Insights</span>
    <span class="nb-pill">Status</span>
  </div>
  <div class="nb-status"><span class="nb-dot"></span> Live comparison ready</div>
</div>
""", unsafe_allow_html=True)

st.markdown(r"""
<div class="nb-hero">
  <h1>Benchmark models with a next-gen UI.</h1>
  <p>Send one prompt to multiple LLMs, then compare speed, cost, and output quality in a polished Streamlit arena.</p>
  <div class="nb-tags">
    <span class="nb-tag">Parallel inference</span>
    <span class="nb-tag">Real-time scoreboard</span>
    <span class="nb-tag">Cost-aware ranking</span>
  </div>
</div>
""", unsafe_allow_html=True)

left, right = st.columns([2.5, 1], gap="large")
with left:
    st.markdown('<div class="nb-panel">', unsafe_allow_html=True)
    st.markdown('<div class="nb-panel-label">Prompt Builder</div>', unsafe_allow_html=True)
    st.markdown('<div class="nb-panel-title">Enter your benchmark question</div>', unsafe_allow_html=True)
    st.markdown('<div class="nb-panel-desc">Ask a technical question, scenario prompt, or decision-support request and compare outputs instantly.</div>', unsafe_allow_html=True)
    prompt = st.text_area(
        "Prompt",
        value=st.session_state["prompt_text"],
        height=240,
        placeholder="Type your prompt here...",
        label_visibility="collapsed",
        key="prompt_text",
    )
    st.markdown('</div>', unsafe_allow_html=True)
with right:
    st.markdown('<div class="nb-panel">', unsafe_allow_html=True)
    st.markdown('<div class="nb-panel-label">Model Arena</div>', unsafe_allow_html=True)
    st.markdown('<div class="nb-panel-title">Choose competitors</div>', unsafe_allow_html=True)
    st.markdown('<div class="nb-panel-desc">Select the models you want to compare in the arena. Each card highlights pricing type and provider.</div>', unsafe_allow_html=True)
    selected_models = st.multiselect(
        "Active models",
        options=MODELS,
        default=st.session_state["selected_models"],
        label_visibility="visible",
        key="selected_models",
    )
    model_cards = '<div class="nb-model-grid">'
    for model_id in MODELS:
        pm = get_provider_meta(model_id)
        short = model_short_name(model_id)
        free = PRICES.get(model_id, {}).get("input", 1) == 0 and PRICES.get(model_id, {}).get("output", 1) == 0
        tag = "Free" if free else "Paid"
        tag_class = "free-tag" if free else "paid-tag"
        model_cards += f'<div class="nb-model-item"><div class="nb-model-icon" style="background:{pm["bg"]};color:{pm["color"]}">{pm["icon"]}</div><div><div class="nb-model-name">{html.escape(short)}</div></div><div class="nb-model-tag {tag_class}">{tag}</div></div>'
    model_cards += '</div>'
    st.markdown(model_cards, unsafe_allow_html=True)
    st.markdown('<div style="margin:1.25rem 0"></div>', unsafe_allow_html=True)
    run_label = f"⚡ Run arena ({len(selected_models)} model{'s' if len(selected_models) != 1 else ''})"
    compare = st.button(run_label, disabled=st.session_state["running"])
    if st.session_state["running"]:
        st.info("Comparison is running. Please wait while the models respond.")
    st.markdown('</div>', unsafe_allow_html=True)

if compare:
    if not prompt.strip():
        st.warning("Please enter a prompt before running the comparison.")
    elif not selected_models:
        st.warning("Select at least one model to compare.")
    else:
        st.session_state["running"] = True
        placeholder_cols = st.columns(len(selected_models), gap="medium")
        placeholders = [col.empty() for col in placeholder_cols]
        for ph, model_id in zip(placeholders, selected_models):
            ph.markdown(render_loading_card(model_id), unsafe_allow_html=True)
        results = [None] * len(selected_models)
        lock = threading.Lock()
        def fetch(index, model_id):
            res = ask(prompt, model_id)
            with lock:
                results[index] = {"model": model_id, **res}
        threads = [threading.Thread(target=fetch, args=(idx, model_id)) for idx, model_id in enumerate(selected_models)]
        for thread in threads:
            thread.start()
        while any(r is None for r in results):
            time.sleep(0.08)
        for thread in threads:
            thread.join()
        st.session_state["running"] = False
        st.session_state["results"] = results
        completed = [r for r in results if not r.get("error") and r.get("latency") is not None and r.get("cost") is not None]
        max_latency = max((r["latency"] for r in completed), default=1)
        max_cost = max((r["cost"] for r in completed), default=0.0001)
        fastest = min(completed, key=lambda r: r["latency"])["model"] if completed else None
        cheapest = min(completed, key=lambda r: r["cost"])["model"] if completed else None
        for ph, result in zip(placeholders, results):
            card_container = ph.container()
            card_container.markdown(render_result_card(result, fastest, cheapest, max_latency, max_cost), unsafe_allow_html=True)
            if not result.get("error") and result.get("answer") and len(result["answer"]) > 320:
                with card_container.expander("Read full response"):
                    st.markdown(f'<div style="color:#d7dee8;line-height:1.8;white-space:pre-wrap">{html.escape(result["answer"])}</div>', unsafe_allow_html=True)

        comparison = render_comparison_summary(results)
        if comparison:
            st.markdown('<div class="nb-panel" style="margin-top:1.4rem; padding: 1.5rem 1.6rem;">', unsafe_allow_html=True)
            st.markdown('<div class="nb-panel-label">Model comparison</div>', unsafe_allow_html=True)
            st.markdown('<div class="nb-panel-title">Four characteristics compared</div>', unsafe_allow_html=True)
            st.markdown('<div class="nb-panel-desc">Latency, cost, input tokens, and output tokens across the selected models.</div>', unsafe_allow_html=True)
            st.markdown('<div class="nb-summary-grid">', unsafe_allow_html=True)
            st.markdown(f'<div class="nb-summary-card"><strong>{comparison["fastest"].split("/")[-1]}</strong><span>Fastest</span></div>', unsafe_allow_html=True)
            st.markdown(f'<div class="nb-summary-card"><strong>{comparison["cheapest"].split("/")[-1]}</strong><span>Cheapest</span></div>', unsafe_allow_html=True)
            st.markdown(f'<div class="nb-summary-card"><strong>{comparison["smallest_input"].split("/")[-1]}</strong><span>Lowest input tokens</span></div>', unsafe_allow_html=True)
            st.markdown(f'<div class="nb-summary-card"><strong>{comparison["smallest_output"].split("/")[-1]}</strong><span>Lowest output tokens</span></div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
            best_meta = comparison["best_details"]
            st.markdown(f'<div class="nb-panel" style="margin-top:1rem; padding: 1.15rem 1.2rem; background: rgba(255,255,255,0.03); border: 1px solid rgba(99,102,241,0.18); border-radius: 22px;">', unsafe_allow_html=True)
            st.markdown(f'<div class="nb-panel-title">Best overall: {comparison["best"].split("/")[-1]}</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="nb-panel-desc">This model has the strongest combined score across latency, cost, input, and output token efficiency.</div>', unsafe_allow_html=True)
            st.markdown('<div class="nb-summary-grid">', unsafe_allow_html=True)
            st.markdown(f'<div class="nb-summary-card"><strong>{best_meta["latency"]:.2f}s</strong><span>Latency</span></div>', unsafe_allow_html=True)
            st.markdown(f'<div class="nb-summary-card"><strong>{format_cost(best_meta["cost"])}</strong><span>Cost</span></div>', unsafe_allow_html=True)
            st.markdown(f'<div class="nb-summary-card"><strong>{best_meta["input_tokens"]}</strong><span>Input tokens</span></div>', unsafe_allow_html=True)
            st.markdown(f'<div class="nb-summary-card"><strong>{best_meta["output_tokens"]}</strong><span>Output tokens</span></div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
elif st.session_state["results"]:
    results = st.session_state["results"]
    completed = [r for r in results if not r.get("error") and r.get("latency") is not None and r.get("cost") is not None]
    max_latency = max((r["latency"] for r in completed), default=1)
    max_cost = max((r["cost"] for r in completed), default=0.0001)
    fastest = min(completed, key=lambda r: r["latency"])["model"] if completed else None
    cheapest = min(completed, key=lambda r: r["cost"])["model"] if completed else None
    st.markdown('<div class="nb-summary-grid">', unsafe_allow_html=True)
    st.markdown(f'<div class="nb-summary-card"><strong>{len(results)}</strong><span>Last run models</span></div>', unsafe_allow_html=True)
    st.markdown(f'<div class="nb-summary-card"><strong>{time.strftime("%H:%M:%S")}</strong><span>Viewed at</span></div>', unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    cards = [col.empty() for col in st.columns(len(results), gap="medium")]
    for card, result in zip(cards, results):
        card_container = card.container()
        card_container.markdown(render_result_card(result, fastest, cheapest, max_latency, max_cost), unsafe_allow_html=True)
        if not result.get("error") and result.get("answer") and len(result["answer"]) > 320:
            with card_container.expander("Read full response"):
                st.markdown(f'<div style="color:#d7dee8;line-height:1.8;white-space:pre-wrap">{html.escape(result["answer"])}</div>', unsafe_allow_html=True)
    comparison = render_comparison_summary(results)
    if comparison:
        st.markdown('<div class="nb-panel" style="margin-top:1.4rem; padding: 1.5rem 1.6rem;">', unsafe_allow_html=True)
        st.markdown('<div class="nb-panel-label">Model comparison</div>', unsafe_allow_html=True)
        st.markdown('<div class="nb-panel-title">Four characteristics compared</div>', unsafe_allow_html=True)
        st.markdown('<div class="nb-panel-desc">Latency, cost, input tokens, and output tokens across the selected models.</div>', unsafe_allow_html=True)
        st.markdown('<div class="nb-summary-grid">', unsafe_allow_html=True)
        st.markdown(f'<div class="nb-summary-card"><strong>{comparison["fastest"].split("/")[-1]}</strong><span>Fastest</span></div>', unsafe_allow_html=True)
        st.markdown(f'<div class="nb-summary-card"><strong>{comparison["cheapest"].split("/")[-1]}</strong><span>Cheapest</span></div>', unsafe_allow_html=True)
        st.markdown(f'<div class="nb-summary-card"><strong>{comparison["smallest_input"].split("/")[-1]}</strong><span>Lowest input tokens</span></div>', unsafe_allow_html=True)
        st.markdown(f'<div class="nb-summary-card"><strong>{comparison["smallest_output"].split("/")[-1]}</strong><span>Lowest output tokens</span></div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        best_meta = comparison["best_details"]
        st.markdown(f'<div class="nb-panel" style="margin-top:1rem; padding: 1.15rem 1.2rem; background: rgba(255,255,255,0.03); border: 1px solid rgba(99,102,241,0.18); border-radius: 22px;">', unsafe_allow_html=True)
        st.markdown(f'<div class="nb-panel-title">Best overall: {comparison["best"].split("/")[-1]}</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="nb-panel-desc">This model has the strongest combined score across latency, cost, input, and output token efficiency.</div>', unsafe_allow_html=True)
        st.markdown('<div class="nb-summary-grid">', unsafe_allow_html=True)
        st.markdown(f'<div class="nb-summary-card"><strong>{best_meta["latency"]:.2f}s</strong><span>Latency</span></div>', unsafe_allow_html=True)
        st.markdown(f'<div class="nb-summary-card"><strong>{format_cost(best_meta["cost"])}</strong><span>Cost</span></div>', unsafe_allow_html=True)
        st.markdown(f'<div class="nb-summary-card"><strong>{best_meta["input_tokens"]}</strong><span>Input tokens</span></div>', unsafe_allow_html=True)
        st.markdown(f'<div class="nb-summary-card"><strong>{best_meta["output_tokens"]}</strong><span>Output tokens</span></div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
else:
    st.markdown(r"""
<div class="empty-state">
  <div class="empty-title">Ready to benchmark your prompt.</div>
  <div class="empty-desc">Type a prompt, select models, and hit Run Arena to compare outputs in a sleek dashboard.</div>
</div>
""", unsafe_allow_html=True)

st.markdown(r"""
<div class="nb-footer">
  <span>NeuralBench · Built in Streamlit</span>
  <span>Pricing shown is illustrative and depends on API usage.</span>
</div>
""", unsafe_allow_html=True)
