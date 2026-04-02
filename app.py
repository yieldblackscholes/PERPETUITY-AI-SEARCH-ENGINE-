import os
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Perpetuity AI",
    layout="wide",
    page_icon="🔍",
    initial_sidebar_state="expanded",
)

from dotenv import load_dotenv
load_dotenv()

from search_engine import multi_search, get_youtube_transcript
from trust_engine  import calculate_trust
from companion     import companion_respond, COMPANIONS, MODELS

# ─────────────────────────────────────────
# STYLES — Perplexity / ChatGPT aesthetic
# ─────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, sans-serif;
}
.stApp {
    background-color: #0d1117 !important;
    color: #e6edf3;
}

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background-color: #161b22 !important;
    border-right: 1px solid #21262d;
    width: 260px !important;
}
section[data-testid="stSidebar"] * { color: #e6edf3 !important; }
section[data-testid="stSidebar"] input {
    background: #0d1117 !important;
    color: #e6edf3 !important;
    border: 1px solid #30363d !important;
    border-radius: 8px !important;
    font-size: 13px !important;
}
section[data-testid="stSidebar"] [data-baseweb="select"] > div {
    background: #0d1117 !important;
    border: 1px solid #30363d !important;
    border-radius: 8px !important;
    font-size: 13px !important;
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"]  { background:transparent; border-bottom:1px solid #21262d; gap:2px; }
.stTabs [data-baseweb="tab"]       { background:transparent; color:#8b949e; border:none; padding:8px 16px; font-size:13px; font-weight:500; }
.stTabs [aria-selected="true"]     { color:#e6edf3 !important; border-bottom:2px solid #58a6ff; }

/* ── Buttons ── */
.stButton > button {
    background: #21262d !important; color: #e6edf3 !important;
    border: 1px solid #30363d !important; border-radius: 8px;
    font-weight: 500; font-size: 13px;
    transition: 0.15s;
}
.stButton > button:hover { background: #30363d !important; border-color:#58a6ff !important; }

/* ── Primary search button ── */
.search-btn > button {
    background: #1f6feb !important; color: white !important;
    border: none !important; border-radius: 10px;
    font-weight: 600; font-size: 14px; padding: 12px 0;
}
.search-btn > button:hover { background: #388bfd !important; }

/* ── Inputs ── */
.stTextInput input {
    background: #161b22 !important; color: #e6edf3 !important;
    border: 1px solid #30363d !important; border-radius: 10px !important;
    font-size: 15px !important; padding: 14px 16px !important;
}
.stTextInput input:focus { border-color: #58a6ff !important; box-shadow: 0 0 0 3px rgba(88,166,255,0.1) !important; }

/* ── Metrics ── */
[data-testid="metric-container"] {
    background: #161b22; border: 1px solid #21262d;
    border-radius: 10px; padding: 14px 16px;
}
[data-testid="metric-container"] label { color: #8b949e !important; font-size: 11px !important; text-transform: uppercase; letter-spacing: 0.5px; }
[data-testid="metric-container"] [data-testid="stMetricValue"] { color: #e6edf3 !important; font-size: 20px !important; font-weight: 600 !important; }

/* ── Cards ── */
.p-card {
    background: #161b22; border: 1px solid #21262d;
    border-radius: 12px; padding: 16px 18px; margin-bottom: 10px;
    transition: border-color 0.15s, transform 0.15s;
}
.p-card:hover { border-color: #388bfd; transform: translateY(-1px); }

/* ── Companion box ── */
.companion-box {
    background: #161b22; border: 1px solid #30363d;
    border-radius: 14px; padding: 24px 26px; margin-bottom: 22px;
    position: relative;
}
.companion-box::before {
    content: ''; position: absolute; top: 0; left: 0;
    right: 0; height: 2px;
    background: linear-gradient(90deg, #1f6feb, #58a6ff, #79c0ff);
    border-radius: 14px 14px 0 0;
}
.companion-header {
    display: flex; align-items: center; gap: 10px; margin-bottom: 16px;
}
.c-avatar {
    width: 36px; height: 36px; border-radius: 50%;
    background: linear-gradient(135deg, #1f6feb, #58a6ff);
    display: flex; align-items: center; justify-content: center;
    font-size: 16px; flex-shrink: 0;
}
.c-name  { font-size: 14px; font-weight: 600; color: #e6edf3; }
.c-model { font-size: 11px; color: #8b949e; margin-top: 1px; }
.companion-text { font-size: 15px; line-height: 1.8; color: #c9d1d9; }

/* ── Source footer ── */
.source-footer {
    font-size: 12px; color: #8b949e; margin-top: 14px;
    padding-top: 12px; border-top: 1px solid #21262d;
}

/* ── Image grid ── */
.img-grid { display: flex; gap: 8px; overflow-x: auto; padding-bottom: 8px; margin: 14px 0; }
.img-grid img { height: 140px; border-radius: 8px; object-fit: cover; flex-shrink: 0; border: 1px solid #21262d; cursor: pointer; transition: 0.15s; }
.img-grid img:hover { border-color: #58a6ff; transform: scale(1.02); }

/* ── Trust bar ── */
.tbar-wrap { background: #21262d; border-radius: 99px; height: 8px; margin: 8px 0 4px; }
.tbar-fill  { height: 8px; border-radius: 99px; transition: width 0.6s ease; }

/* ── YouTube ── */
.yt-card { background:#161b22; border:1px solid #21262d; border-radius:10px; overflow:hidden; margin-bottom:12px; transition:0.15s; }
.yt-card:hover { border-color:#58a6ff; }
.yt-card img { width:100%; height:126px; object-fit:cover; display:block; }
.yt-title { padding:10px 12px; font-size:12px; font-weight:500; color:#c9d1d9; line-height:1.4; }
.yt-auth  { padding:0 12px 10px; font-size:11px; color:#8b949e; }

/* ── Banners ── */
.binfo { background:rgba(56,139,253,0.08); border:1px solid rgba(56,139,253,0.2); border-radius:10px; padding:12px 16px; color:#79c0ff; font-size:13px; margin:10px 0; }

/* ── Badges ── */
.badge { display:inline-block; font-size:11px; padding:2px 8px; border-radius:99px; margin-right:4px; background:#21262d; color:#8b949e; }
.badge-blue { background:rgba(88,166,255,0.1); color:#58a6ff; }
.badge-green { background:rgba(63,185,80,0.1); color:#56d364; }
.badge-gold { background:rgba(230,180,50,0.1); color:#e3b341; }

/* ── Sidebar nav items ── */
.nav-item {
    display: flex; align-items: center; gap: 10px;
    padding: 8px 12px; border-radius: 8px; cursor: pointer;
    font-size: 13px; color: #8b949e; transition: 0.15s; margin-bottom: 2px;
}
.nav-item:hover { background: #21262d; color: #e6edf3; }
.nav-item.active { background: #21262d; color: #e6edf3; font-weight: 500; }

/* ── Section header ── */
.sec-header { font-size: 11px; font-weight: 600; color: #8b949e; letter-spacing: 1px; text-transform: uppercase; margin: 20px 0 8px; }

/* ── Model selector ── */
.model-pill {
    display: inline-flex; align-items: center; gap: 6px;
    background: #21262d; border: 1px solid #30363d; border-radius: 99px;
    padding: 5px 12px; font-size: 12px; font-weight: 500; color: #e6edf3;
    cursor: pointer; transition: 0.15s; margin-right: 6px; margin-bottom: 6px;
}
.model-pill.selected { background: #1f3a5c; border-color: #58a6ff; color: #58a6ff; }

a { color: #58a6ff !important; text-decoration: none; }
a:hover { text-decoration: underline; }
hr { border: none; border-top: 1px solid #21262d; margin: 18px 0; }

/* Hide streamlit branding */
#MainMenu, footer, header { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────
# SESSION STATE
# ─────────────────────────────────────────
if "history" not in st.session_state:
    st.session_state.history = []
if "voice_query" not in st.session_state:
    st.session_state.voice_query = ""

# ─────────────────────────────────────────
# SIDEBAR — ChatGPT style
# ─────────────────────────────────────────
with st.sidebar:
    # Logo small
    st.markdown("""
    <div style="display:flex;align-items:center;gap:10px;padding:12px 4px 16px;">
      <div style="width:32px;height:32px;background:linear-gradient(135deg,#1f6feb,#58a6ff);border-radius:8px;display:flex;align-items:center;justify-content:center;font-size:16px;">🔍</div>
      <div>
        <div style="font-size:15px;font-weight:700;color:#e6edf3;">Perpetuity AI</div>
        <div style="font-size:10px;color:#8b949e;letter-spacing:0.5px;">RESEARCH PLATFORM</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # New chat button
    if st.button("✏️  New Research", use_container_width=True):
        st.session_state.voice_query = ""
        st.rerun()

    st.markdown('<div class="sec-header">Companion</div>', unsafe_allow_html=True)
    companion = st.selectbox("companion", options=list(COMPANIONS.keys()),
                              index=0, label_visibility="collapsed")
    c_info = COMPANIONS[companion]
    st.markdown(f'<div style="font-size:12px;color:#8b949e;margin-bottom:2px;">{c_info["desc"]}</div>',
                unsafe_allow_html=True)

    st.markdown('<div class="sec-header">Model</div>', unsafe_allow_html=True)
    model_choice = st.selectbox("model", options=list(MODELS.keys()),
                                 index=0, label_visibility="collapsed")
    model_desc = {"⚡ Fast": "Best for quick answers", "🧠 Smart": "Balanced accuracy", "🚀 Advanced": "Deep research"}
    st.markdown(f'<div style="font-size:12px;color:#8b949e;">{model_desc.get(model_choice,"")}</div>',
                unsafe_allow_html=True)

    st.markdown('<div class="sec-header">Options</div>', unsafe_allow_html=True)
    show_images      = st.checkbox("Show image results", value=True)
    show_transcripts = st.checkbox("Video transcripts", value=False)
    show_extra       = st.checkbox("Crypto & country data", value=True)

    # Recent history
    if st.session_state.history:
        st.markdown('<div class="sec-header">Recent</div>', unsafe_allow_html=True)
        for item in st.session_state.history[-5:][::-1]:
            q = item[:30] + "..." if len(item) > 30 else item
            st.markdown(f'<div class="nav-item">🕐 {q}</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────
# MAIN — LOGO via components.html
# ─────────────────────────────────────────
components.html("""
<div style="background:#0d1117;padding:28px 0 6px;">
<svg width="100%" viewBox="0 0 740 80" xmlns="http://www.w3.org/2000/svg">
  <polygon points="30,7 54,7 66,28 54,49 30,49 18,28" fill="#58a6ff" opacity="0.15"/>
  <polygon points="30,11 51,11 62,28 51,45 30,45 19,28" fill="none" stroke="#58a6ff" stroke-width="1.4"/>
  <rect x="27" y="34" width="5"  height="7"  rx="1" fill="#58a6ff"/>
  <rect x="34" y="28" width="5"  height="13" rx="1" fill="#58a6ff"/>
  <rect x="41" y="22" width="5"  height="19" rx="1" fill="#58a6ff"/>
  <rect x="48" y="16" width="5"  height="25" rx="1" fill="#58a6ff"/>
  <polyline points="29.5,37 36.5,31 43.5,25 50.5,19" fill="none" stroke="#79c0ff" stroke-width="1.6" stroke-linecap="round"/>
  <circle cx="50.5" cy="19" r="2.4" fill="#79c0ff"/>
  <text x="78" y="38" font-family="Inter,'Segoe UI',Arial,sans-serif" font-size="30" font-weight="700" letter-spacing="-0.5" fill="#e6edf3">PERPETUITY</text>
  <rect x="658" y="14" width="50" height="26" rx="6" fill="#1f6feb"/>
  <text x="683" y="32" font-family="Inter,'Segoe UI',Arial,sans-serif" font-size="13" font-weight="700" fill="white" text-anchor="middle">AI</text>
  <text x="78" y="62" font-family="Inter,'Segoe UI',Arial,sans-serif" font-size="10.5" fill="#8b949e" letter-spacing="2">INTELLIGENT RESEARCH · POWERED BY TRUSTED SOURCES</text>
  <line x1="78" y1="70" x2="708" y2="70" stroke="#58a6ff" stroke-width="0.5" opacity="0.2"/>
</svg>
</div>
""", height=96, scrolling=False)

# ─────────────────────────────────────────
# SEARCH BAR  with voice button
# ─────────────────────────────────────────
# Voice input widget
voice_result = components.html("""
<div style="background:#0d1117;padding:0 0 8px;">
  <div id="voice-status" style="font-size:12px;color:#8b949e;min-height:18px;margin-bottom:4px;"></div>
  <button id="micBtn" onclick="toggleVoice()"
    style="background:#21262d;color:#8b949e;border:1px solid #30363d;
           border-radius:8px;padding:8px 16px;font-size:13px;cursor:pointer;
           display:inline-flex;align-items:center;gap:6px;transition:0.2s;"
    onmouseover="this.style.borderColor='#58a6ff';this.style.color='#58a6ff'"
    onmouseout="this.style.borderColor='#30363d';this.style.color='#8b949e'">
    🎙️ Speak your question
  </button>
  <input type="hidden" id="voiceOut" value="">
</div>
<script>
var recognition = null;
var isListening = false;

function toggleVoice() {
  if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
    document.getElementById('voice-status').textContent = '⚠️ Voice not supported in this browser. Use Chrome.';
    return;
  }
  if (isListening) {
    recognition.stop();
    return;
  }
  var SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  recognition = new SpeechRecognition();
  recognition.lang = 'en-US';
  recognition.continuous = false;
  recognition.interimResults = true;

  recognition.onstart = function() {
    isListening = true;
    document.getElementById('micBtn').innerHTML = '🔴 Listening... (click to stop)';
    document.getElementById('micBtn').style.borderColor = '#ff7b72';
    document.getElementById('micBtn').style.color = '#ff7b72';
    document.getElementById('voice-status').textContent = '🎙️ Speak now...';
  };
  recognition.onresult = function(e) {
    var transcript = Array.from(e.results).map(r => r[0].transcript).join('');
    document.getElementById('voice-status').textContent = '💬 "' + transcript + '"';
    if (e.results[0].isFinal) {
      document.getElementById('voiceOut').value = transcript;
      // Send to Streamlit via URL param trick
      var url = new URL(window.parent.location.href);
      url.searchParams.set('voice_query', transcript);
      window.parent.history.replaceState({}, '', url);
      document.getElementById('voice-status').textContent = '✅ Captured: "' + transcript + '" — type it in the search box above and click Research Now';
    }
  };
  recognition.onend = function() {
    isListening = false;
    document.getElementById('micBtn').innerHTML = '🎙️ Speak your question';
    document.getElementById('micBtn').style.borderColor = '#30363d';
    document.getElementById('micBtn').style.color = '#8b949e';
  };
  recognition.onerror = function(e) {
    document.getElementById('voice-status').textContent = '⚠️ Error: ' + e.error;
    isListening = false;
  };
  recognition.start();
}
</script>
""", height=70, scrolling=False)

col_search, col_btn = st.columns([5, 1])
with col_search:
    query = st.text_input(
        "search",
        placeholder="Ask anything — research a topic, person, event, or concept...",
        label_visibility="collapsed",
        value=st.session_state.voice_query,
    )
with col_btn:
    st.markdown('<div class="search-btn">', unsafe_allow_html=True)
    run = st.button("Research →", use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────
# WELCOME SCREEN
# ─────────────────────────────────────────
if not run or not query:
    st.markdown("""
    <div style="text-align:center;padding:48px 0 36px;">
      <div style="font-size:13px;color:#8b949e;max-width:500px;margin:0 auto 36px;line-height:1.8;letter-spacing:0.2px;">
        Research anything. Perpetuity AI searches across the web, news, encyclopedias,
        videos, and markets simultaneously — then delivers a verified, cited answer
        through your personal AI companion.
      </div>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    for col, icon, title, desc in [
        (c1, "🌐", "Multi-Source Search",   "Web, news, encyclopedias, videos"),
        (c2, "🛡️", "Verified Answers",       "Cross-source accuracy scoring"),
        (c3, "🤖", "AI Companion",            "Choose your research partner"),
        (c4, "🖼️", "Visual Results",          "Images, videos, and data"),
    ]:
        col.markdown(f"""
        <div class="p-card" style="text-align:center;padding:22px 16px;">
          <div style="font-size:26px;margin-bottom:10px;">{icon}</div>
          <div style="font-size:13px;font-weight:600;color:#e6edf3;margin-bottom:5px;">{title}</div>
          <div style="font-size:12px;color:#8b949e;line-height:1.5;">{desc}</div>
        </div>
        """, unsafe_allow_html=True)

    # Example queries
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div style="font-size:12px;color:#8b949e;text-align:center;margin-bottom:12px;">Try asking:</div>', unsafe_allow_html=True)
    ex_cols = st.columns(4)
    examples = ["Bitcoin 2025 outlook", "Climate change latest", "OpenAI GPT-5", "India space program"]
    for i, ex in enumerate(examples):
        ex_cols[i].markdown(f'<div class="p-card" style="text-align:center;padding:10px;cursor:pointer;font-size:13px;color:#8b949e;">{ex}</div>', unsafe_allow_html=True)
    st.stop()

# ─────────────────────────────────────────
# RUN RESEARCH
# ─────────────────────────────────────────
if query not in st.session_state.history:
    st.session_state.history.append(query)

with st.spinner("Searching across sources..."):
    results = multi_search(query)
    trust   = calculate_trust(results)

with st.spinner(f"Generating answer..."):
    companion_reply = companion_respond(
        query=query, trust=trust, results=results,
        companion=companion, model_label=model_choice,
    )

cname  = companion.split()[0]
cavatar = companion.split()[-1] if len(companion.split()) > 1 else "🤖"

# ─────────────────────────────────────────
# TABS
# ─────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "Answer", "Sources", "Images", "Videos", "Deep Dive", "Data"
])

# ══════════════════════════
#   TAB 1 — ANSWER
# ══════════════════════════
with tab1:

    # Companion answer
    st.markdown(f"""
    <div class="companion-box">
      <div class="companion-header">
        <div class="c-avatar">{cavatar}</div>
        <div>
          <div class="c-name">{cname}</div>
          <div class="c-model">{model_choice} · {companion.split()[0]}'s perspective</div>
        </div>
      </div>
      <div class="companion-text">{companion_reply}</div>
      <div class="source-footer">
        Powered by DuckDuckGo, Wikipedia, and trusted news sources
      </div>
    </div>
    """, unsafe_allow_html=True)

    # Voice playback
    safe_text = companion_reply.replace("'","\\'").replace("\n"," ")[:600]
    components.html(f"""
    <div style="background:#0d1117;padding:4px 0 12px;">
      <button onclick="(function(){{
        window.speechSynthesis.cancel();
        var u=new SpeechSynthesisUtterance('{safe_text}');
        u.rate=0.95;u.pitch=1.05;
        var vs=window.speechSynthesis.getVoices();
        var v=vs.find(x=>x.lang==='en-US'&&(x.name.includes('Female')||x.name.includes('Samantha')||x.name.includes('Karen')))||vs.find(x=>x.lang==='en-US')||vs[0];
        if(v)u.voice=v;
        window.speechSynthesis.speak(u);
      }})()"
        style="background:#21262d;color:#8b949e;border:1px solid #30363d;border-radius:8px;
               padding:7px 14px;font-size:12px;cursor:pointer;margin-right:8px;">
        🔊 Listen
      </button>
      <button onclick="window.speechSynthesis.cancel()"
        style="background:transparent;color:#8b949e;border:1px solid #21262d;border-radius:8px;
               padding:7px 14px;font-size:12px;cursor:pointer;">
        ⏹ Stop
      </button>
    </div>
    """, height=50, scrolling=False)

    # Stats row
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Accuracy Score",  f"{trust['score']}/100")
    m2.metric("Sentiment",       trust['sentiment_label'].split()[0])
    m3.metric("Sources Checked", trust['total_sources'])
    m4.metric("Consistency",     f"{int(trust['consistency']*100)}%")

    # Image preview
    images = results.get("images", [])
    if images and show_images:
        st.markdown("<hr>", unsafe_allow_html=True)
        st.markdown('<div style="font-size:13px;font-weight:600;color:#e6edf3;margin-bottom:8px;">Related Images</div>', unsafe_allow_html=True)
        img_tags = "".join([f'<img src="{u}" onerror="this.style.display=\'none\'">' for u in images[:6]])
        st.markdown(f'<div class="img-grid">{img_tags}</div>', unsafe_allow_html=True)

    # Wikipedia highlight
    wiki = results.get("wikipedia")
    if wiki:
        st.markdown("<hr>", unsafe_allow_html=True)
        thumb_html = f'<img src="{wiki["thumb"]}" style="width:80px;height:80px;object-fit:cover;border-radius:8px;float:right;margin-left:14px;" onerror="this.style.display=\'none\'">' if wiki.get("thumb") else ""
        st.markdown(f"""
        <div class="p-card">
          {thumb_html}
          <span class="badge badge-blue">Wikipedia</span><br>
          <a href="{wiki['url']}" target="_blank" style="font-size:15px;font-weight:600;">{wiki['title']}</a>
          <p style="font-size:13px;color:#8b949e;margin-top:8px;line-height:1.65;margin-bottom:0;">{wiki['snippet'][:400]}</p>
          <div style="clear:both;"></div>
        </div>
        """, unsafe_allow_html=True)

    # Top news
    news_list = results.get("news",[]) or results.get("market",[])
    if news_list:
        st.markdown('<div style="font-size:13px;font-weight:600;color:#e6edf3;margin:16px 0 10px;">Latest Coverage</div>', unsafe_allow_html=True)
        for item in news_list[:3]:
            img_html = f'<img src="{item["image"]}" style="width:70px;height:70px;object-fit:cover;border-radius:6px;float:right;margin-left:12px;" onerror="this.style.display=\'none\'">' if item.get("image") else ""
            st.markdown(f"""
            <div class="p-card">
              {img_html}
              <span class="badge badge-green">{item.get('source','')}</span>
              <span style="font-size:11px;color:#8b949e;"> · {item.get('published','')}</span><br>
              <a href="{item.get('url','#')}" target="_blank" style="font-size:14px;font-weight:500;">{item.get('title','')}</a>
              <p style="font-size:12px;color:#8b949e;margin-top:5px;margin-bottom:0;line-height:1.5;clear:both;">{item.get('snippet','')[:180]}</p>
            </div>
            """, unsafe_allow_html=True)

# ══════════════════════════
#   TAB 2 — SOURCES
# ══════════════════════════
with tab2:
    st.markdown("### All Sources")

    all_items = []
    for item in results.get("news",   []): item["_t"]="news";   all_items.append(item)
    for item in results.get("market", []): item["_t"]="market"; all_items.append(item)
    for item in results.get("web",    []): item["_t"]="web";    all_items.append(item)

    for item in all_items:
        score  = item.get("sentiment_score")
        pub    = item.get("published","")
        src    = item.get("source","")
        s_html = ""
        if score is not None:
            sc = "#56d364" if score > 0 else "#ff7b72"
            s_html = f'<span style="font-size:11px;color:{sc};margin-left:6px;">{score:+.3f}</span>'
        st.markdown(f"""
        <div class="p-card">
          <span class="badge">{src}</span>
          {'<span style="font-size:11px;color:#8b949e;"> · '+pub+'</span>' if pub else ''}
          {s_html}<br>
          <a href="{item.get('url','#')}" target="_blank" style="font-size:14px;font-weight:500;">{item.get('title','')}</a>
          <p style="font-size:12px;color:#8b949e;margin-top:5px;margin-bottom:0;line-height:1.5;">{item.get('snippet','')[:280]}</p>
        </div>
        """, unsafe_allow_html=True)

# ══════════════════════════
#   TAB 3 — IMAGES
# ══════════════════════════
with tab3:
    st.markdown("### Images")
    images = results.get("images", [])
    if not images:
        st.markdown('<div class="binfo">No images found for this topic.</div>', unsafe_allow_html=True)
    else:
        cols = st.columns(3)
        for i, url in enumerate(images):
            with cols[i % 3]:
                st.markdown(f'<img src="{url}" style="width:100%;border-radius:10px;border:1px solid #21262d;margin-bottom:8px;" onerror="this.style.display=\'none\'">',
                            unsafe_allow_html=True)

# ══════════════════════════
#   TAB 4 — VIDEOS
# ══════════════════════════
with tab4:
    st.markdown("### Videos")
    yt = results.get("youtube",[])
    if not yt:
        st.markdown('<div class="binfo">No videos found. Try a more specific topic.</div>', unsafe_allow_html=True)
    else:
        cols = st.columns(3)
        for i, v in enumerate(yt):
            with cols[i % 3]:
                thumb = v.get("thumbnail","")
                t_html = f'<img src="{thumb}" alt="">' if thumb else '<div style="height:126px;background:#21262d;"></div>'
                st.markdown(f"""
                <a href="{v.get('url','#')}" target="_blank" style="text-decoration:none;">
                  <div class="yt-card">
                    {t_html}
                    <div class="yt-title">{v.get('title','')}</div>
                    {'<div class="yt-auth">'+v['author']+'</div>' if v.get('author') else ''}
                  </div>
                </a>
                """, unsafe_allow_html=True)
                if show_transcripts and v.get("video_id"):
                    with st.expander("Transcript"):
                        with st.spinner("Loading..."):
                            t = get_youtube_transcript(v["video_id"])
                        if t:
                            st.text_area("", t, height=160, label_visibility="collapsed")
                        else:
                            st.caption("Not available.")

# ══════════════════════════
#   TAB 5 — DEEP DIVE
# ══════════════════════════
with tab5:
    st.markdown("### Trust & Accuracy Breakdown")

    left, right = st.columns([1, 2])
    with left:
        c   = trust["color"]
        pct = trust["score"]
        st.markdown(f"""
        <div style="text-align:center;background:#161b22;border:1px solid #21262d;border-radius:14px;padding:28px 16px;">
          <div style="font-size:60px;font-weight:800;color:{c};line-height:1;">{pct}</div>
          <div style="font-size:12px;color:#8b949e;margin-top:4px;text-transform:uppercase;letter-spacing:1px;">Accuracy Score</div>
          <div style="font-size:14px;font-weight:500;color:{c};margin-top:10px;">{trust['label']}</div>
          <div class="tbar-wrap" style="margin-top:14px;">
            <div class="tbar-fill" style="width:{pct}%;background:{c};"></div>
          </div>
        </div>
        """, unsafe_allow_html=True)

    with right:
        for lbl, val, desc in [
            ("Source Agreement",  f"{int(trust['consistency']*100)}%", "How consistently sources report the same facts"),
            ("Coverage Breadth",  f"{int(trust['diversity']*100)}%",   "How many independent platforms were checked"),
            ("Overall Sentiment", trust["sentiment_label"],            f"Aggregate tone across all sources · {trust['sentiment_avg']:+.3f}"),
            ("Total Results",     str(trust["total_sources"]),         "Individual articles and pages analysed"),
        ]:
            st.markdown(f"""
            <div class="p-card" style="display:flex;justify-content:space-between;align-items:center;">
              <div>
                <div style="font-size:13px;font-weight:500;color:#e6edf3;">{lbl}</div>
                <div style="font-size:11px;color:#8b949e;margin-top:2px;">{desc}</div>
              </div>
              <div style="font-size:20px;font-weight:700;color:#58a6ff;white-space:nowrap;margin-left:16px;">{val}</div>
            </div>
            """, unsafe_allow_html=True)

    # Wikipedia full
    wiki = results.get("wikipedia")
    if wiki:
        st.markdown("<hr>", unsafe_allow_html=True)
        st.markdown(f"""
        <div class="p-card">
          <span class="badge badge-blue">Wikipedia</span><br><br>
          <a href="{wiki['url']}" target="_blank" style="font-size:20px;font-weight:700;">{wiki['title']}</a>
          <p style="font-size:14px;color:#c9d1d9;margin-top:12px;line-height:1.8;">{wiki['snippet']}</p>
          <a href="{wiki['url']}" target="_blank" style="font-size:12px;">Read full article →</a>
        </div>
        """, unsafe_allow_html=True)

    # Books
    books = results.get("books",[])
    if books:
        st.markdown("<hr>", unsafe_allow_html=True)
        st.markdown('<div style="font-size:13px;font-weight:600;color:#e6edf3;margin-bottom:10px;">Related Books</div>', unsafe_allow_html=True)
        for b in books:
            st.markdown(f'<div class="p-card"><a href="{b["url"]}" target="_blank" style="font-size:14px;font-weight:500;">{b["title"]}</a><br><span style="font-size:12px;color:#8b949e;">{b.get("author","")} {("· "+str(b["year"])) if b.get("year") else ""}</span></div>',
                        unsafe_allow_html=True)

# ══════════════════════════
#   TAB 6 — DATA
# ══════════════════════════
with tab6:
    st.markdown("### Live Data")

    crypto = results.get("crypto")
    if crypto and show_extra:
        chg = crypto.get("change_24h", 0)
        cc  = "#56d364" if chg >= 0 else "#ff7b72"
        mc  = crypto.get("market_cap", 0)
        mc_s = f"${mc/1e9:.1f}B" if mc > 1e9 else f"${mc/1e6:.0f}M"
        st.markdown(f"""
        <div class="p-card">
          <span class="badge badge-gold">Live Price</span><br>
          <span style="font-size:22px;font-weight:700;color:#e6edf3;">{crypto['name']} ({crypto['symbol']})</span><br>
          <span style="font-size:32px;font-weight:800;color:#e3b341;">${crypto['price_usd']:,.2f}</span>
          <span style="font-size:14px;color:{cc};margin-left:12px;">{chg:+.2f}% today</span><br>
          <span style="font-size:12px;color:#8b949e;">Market cap: {mc_s}</span>
        </div>
        """, unsafe_allow_html=True)

    country = results.get("country")
    if country and show_extra:
        pop = country.get("population", 0)
        pop_s = f"{pop/1e6:.1f}M" if pop > 1e6 else f"{pop:,}"
        flag = f'<img src="{country["flag"]}" style="height:24px;border-radius:3px;vertical-align:middle;margin-right:8px;">' if country.get("flag") else ""
        st.markdown(f"""
        <div class="p-card">
          <span class="badge">Country</span><br>
          {flag}<span style="font-size:20px;font-weight:700;color:#e6edf3;">{country['name']}</span><br>
          <span style="font-size:13px;color:#8b949e;">
            Capital: <b style="color:#e6edf3">{country['capital']}</b> &nbsp;·&nbsp;
            Region: <b style="color:#e6edf3">{country['region']}</b> &nbsp;·&nbsp;
            Population: <b style="color:#e6edf3">{pop_s}</b>
          </span>
        </div>
        """, unsafe_allow_html=True)

    if not crypto and not country:
        st.markdown('<div class="binfo">No live data available for this query. Try searching for a cryptocurrency (e.g. "bitcoin") or a country name.</div>',
                    unsafe_allow_html=True)