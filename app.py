"""
🛰️ MemeLang IDE v2.0 — The Brainrot Edition
A Streamlit-based web IDE for the MemeLang programming language.
Dark premium aesthetic with Web Audio sounds and CSS animations.
"""
import streamlit as st
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from compiler.parser import parse
from compiler.interpreter import Interpreter
from compiler.translator import memelang_to_python, python_to_memelang
from compiler.utils import ast_to_dot
import pandas as pd
import time
from compiler.errors import MemeLangError, MemeGGExit
from compiler.sounds import get_sound_js_for_events
from compiler.animations import ANIMATION_CSS, get_event_html, get_reaction_html, get_aura_float_html
from compiler.samples import SAMPLES, KEYWORD_REF

st.set_page_config(page_title="MemeLang IDE 🛰️", page_icon="🛰️", layout="wide", initial_sidebar_state="expanded")

defaults = {
    "aura": 1000, "compile_count": 0, "error_count": 0, "success_count": 0,
    "last_output": "", "last_status": None, "last_error": None,
    "last_events": [], "last_ast_dot": None, "achievements": set(),
    "sounds_on": True, "last_aura_change": 0,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ─── Dark Premium CSS ──────────────────────────────────────
def inject_css():
    st.html("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500;700&display=swap');
    .stApp{font-family:'Inter',-apple-system,sans-serif!important;background:#09090b!important;color:#e4e4e7!important}
    .stApp::before{content:'';position:fixed;top:-20%;left:-10%;width:500px;height:700px;background:linear-gradient(135deg,rgba(124,58,237,0.08) 0%,rgba(99,102,241,0.04) 40%,transparent 70%);transform:rotate(-15deg);pointer-events:none;z-index:0}
    .stApp::after{content:'';position:fixed;top:-10%;right:-5%;width:400px;height:600px;background:linear-gradient(225deg,rgba(99,102,241,0.06) 0%,rgba(139,92,246,0.03) 40%,transparent 70%);transform:rotate(10deg);pointer-events:none;z-index:0}
    [data-testid="stSidebar"]{background:linear-gradient(180deg,#0f0f14 0%,#111116 100%)!important;border-right:1px solid #1c1c22!important}
    [data-testid="stSidebar"] *:not([data-testid="stIconMaterial"]):not(.material-symbols-rounded):not([class*="icon"]):not([data-baseweb="icon"]){color:#a1a1aa!important}
    [data-testid="stSidebar"] .stMarkdown h2{color:#fafafa!important;font-weight:700!important;font-size:1.1rem!important}
    [data-testid="stSidebar"] .stMarkdown h3{color:#d4d4d8!important;font-weight:600!important;font-size:0.9rem!important}
    [data-testid="stSidebar"] .stMarkdown hr{border-color:#1c1c22!important}
    .hero{position:relative;background:linear-gradient(135deg,#0f0f14 0%,#13111c 50%,#0f0f14 100%);border:1px solid #1c1c22;border-radius:16px;padding:48px 44px;margin-bottom:32px;overflow:hidden}
    .hero::before{content:'';position:absolute;top:0;left:0;right:0;bottom:0;background:radial-gradient(ellipse at 20% 50%,rgba(124,58,237,0.1) 0%,transparent 60%),radial-gradient(ellipse at 80% 50%,rgba(99,102,241,0.06) 0%,transparent 60%);pointer-events:none;animation:ml-hero-pulse 4s ease-in-out infinite}
    .hero::after{content:'';position:absolute;top:-50%;left:30%;width:200px;height:400px;background:linear-gradient(180deg,rgba(124,58,237,0.08) 0%,transparent 100%);transform:rotate(30deg);pointer-events:none}
    .hero h1{font-family:'Inter',sans-serif;font-weight:800;font-size:3rem;color:#fafafa;margin:0 0 10px 0;position:relative;z-index:1;letter-spacing:-0.03em;line-height:1.1}
    .hero .sub{color:#71717a;font-size:1.05rem;font-weight:400;margin:0;position:relative;z-index:1}
    .hero .tag{display:inline-block;background:rgba(124,58,237,0.15);border:1px solid rgba(124,58,237,0.25);padding:4px 14px;border-radius:20px;font-size:0.75rem;font-weight:500;color:#a78bfa;margin-top:16px;position:relative;z-index:1}
    .sec-label{font-family:'Inter',sans-serif;font-weight:600;font-size:0.72rem;text-transform:uppercase;letter-spacing:0.08em;color:#71717a;margin-bottom:12px}
    .term{background:#0c0c10;border:1px solid #1c1c22;border-radius:12px;padding:0;font-family:'JetBrains Mono',monospace;font-size:0.82rem;line-height:1.8;color:#86efac;min-height:200px;max-height:400px;overflow-y:auto}
    .term-bar{display:flex;align-items:center;gap:6px;padding:12px 18px;border-bottom:1px solid #1c1c22;background:rgba(255,255,255,0.01)}
    .term-dot{width:9px;height:9px;border-radius:50%}.dot-r,.dot-y,.dot-g{background:#3f3f46}
    .term-name{font-family:'Inter',sans-serif;font-size:0.7rem;color:#3f3f46;margin-left:8px;font-weight:500}
    .term-body{padding:16px 20px}
    .term-line{padding:1px 0;animation:ml-slidein 0.3s ease-out}.t-p{color:#7c3aed;font-weight:600}.t-dim{color:#3f3f46}
    .status-ok{background:rgba(34,197,94,0.08);border:1px solid rgba(34,197,94,0.2);border-radius:10px;padding:12px 18px;color:#4ade80;font-weight:600;font-size:0.88rem;margin-bottom:14px}
    .status-gg{background:rgba(124,58,237,0.08);border:1px solid rgba(124,58,237,0.2);border-radius:14px;padding:32px 24px;text-align:center;margin-bottom:14px}
    .status-gg h2{font-family:'Inter',sans-serif;font-weight:800;font-size:2rem;color:#fafafa;margin:0 0 6px 0}
    .status-gg p{color:#71717a;margin:0;font-size:0.9rem}
    .status-err{background:rgba(239,68,68,0.06);border:1px solid rgba(239,68,68,0.15);border-radius:12px;padding:20px 22px;position:relative;overflow:hidden;animation:ml-shake 0.4s ease-in-out}
    .status-err::before{content:'';position:absolute;top:0;left:0;right:0;height:2px;background:linear-gradient(90deg,#ef4444,#f97316,#ef4444);background-size:200% 100%;animation:stripe 2s linear infinite}
    @keyframes stripe{0%{background-position:200% 0}100%{background-position:-200% 0}}
    .err-title{font-weight:700;font-size:0.75rem;text-transform:uppercase;letter-spacing:0.08em;color:#ef4444;margin-bottom:8px}
    .err-msg{font-family:'JetBrains Mono',monospace;font-size:0.82rem;color:#fca5a5;line-height:1.6}
    .err-aura{margin-top:10px;font-weight:600;color:#71717a;font-size:0.82rem}.err-aura span{color:#ef4444}
    .w-flash{position:fixed;top:0;left:0;width:100vw;height:100vh;background:rgba(239,68,68,0.06);z-index:9999;pointer-events:none;animation:w-fade 1.5s ease-out forwards}
    @keyframes w-fade{0%{opacity:1}100%{opacity:0}}
    .w-txt{position:fixed;top:50%;left:50%;transform:translate(-50%,-50%);font-family:'Inter',sans-serif;font-weight:900;font-size:5rem;color:#ef4444;text-shadow:0 0 60px rgba(239,68,68,0.3);z-index:10000;pointer-events:none;letter-spacing:0.15em;animation:w-zoom 2s ease-out forwards}
    @keyframes w-zoom{0%{opacity:0;transform:translate(-50%,-50%) scale(3)}15%{opacity:1;transform:translate(-50%,-50%) scale(1)}70%{opacity:1}100%{opacity:0}}
    .aura-box{background:#111116;border:1px solid #1c1c22;border-radius:12px;padding:18px 16px;margin-bottom:16px}
    .aura-lbl{font-weight:600;font-size:0.68rem;text-transform:uppercase;letter-spacing:0.1em;color:#a1a1aa;margin-bottom:8px}
    .aura-val{font-weight:800;font-size:2.5rem;color:#ffb38a;line-height:1.1;letter-spacing:-0.03em;text-shadow:0 0 15px rgba(255,179,138,0.3)}
    .aura-val .purple{color:#ffb38a;text-shadow:0 0 10px #ffb38a,0 0 20px rgba(255,179,138,0.3)}
    .aura-track{height:6px;border-radius:3px;background:#1c1c22;margin-top:16px;overflow:hidden}
    .aura-fill{height:100%;border-radius:3px;background:linear-gradient(90deg,#8b5cf6,#c084fc);transition:width 0.5s ease}
    .s-box{background:#111116;border:1px solid #1c1c22;border-radius:10px;padding:12px 16px;text-align:left}
    .s-lbl{font-size:0.65rem;text-transform:uppercase;letter-spacing:0.08em;color:#71717a;margin-bottom:8px;font-weight:600}
    .s-num{font-size:1.8rem;font-weight:800;color:#fafafa;letter-spacing:-0.03em}
    .kw{background:#111116;border:1px solid #1c1c22;border-radius:8px;padding:8px 12px;margin-bottom:4px;transition:border-color 0.2s}.kw:hover{border-color:#27272a}
    .kw-n{font-family:'JetBrains Mono',monospace;font-weight:700;color:#a78bfa;font-size:0.82rem}
    .kw-d{font-size:0.7rem;color:#52525b;margin-top:1px}.kw-e{font-family:'JetBrains Mono',monospace;font-size:0.65rem;color:#3f3f46;margin-top:3px}
    .ach{background:rgba(124,58,237,0.06);border:1px solid rgba(124,58,237,0.12);border-radius:8px;padding:5px 10px;margin-bottom:3px;font-size:0.75rem;color:#a78bfa;font-weight:500}
    .wait{background:#0c0c10;border:1px dashed #1c1c22;border-radius:14px;padding:44px 24px;text-align:center}
    .wait .ic{font-size:2.5rem;margin-bottom:14px;opacity:0.6}.wait .wm{font-size:0.95rem;font-weight:600;color:#52525b}.wait .ws{font-size:0.82rem;color:#3f3f46;margin-top:4px}
    .tr-lbl{font-weight:600;font-size:0.72rem;text-transform:uppercase;letter-spacing:0.08em;color:#71717a;margin-bottom:8px}
    .stTabs [data-baseweb="tab-list"]{gap:2px;background:#0c0c10;border:1px solid #1c1c22;border-radius:10px;padding:3px}
    .stTabs [data-baseweb="tab"]{border-radius:8px;font-family:'Inter',sans-serif!important;font-weight:500;font-size:0.85rem;color:#71717a!important}
    .stTabs [data-baseweb="tab"][aria-selected="true"]{background:#18181b!important;color:#fafafa!important}
    .stTabs [data-baseweb="tab-highlight"]{background:transparent!important}
    .stTabs [data-baseweb="tab-border"]{display:none!important}
    .stTextArea textarea{background:#0c0c10!important;border:1px solid #1c1c22!important;border-radius:10px!important;color:#e4e4e7!important;font-family:'JetBrains Mono',monospace!important;font-size:0.85rem!important}
    .stTextArea textarea:focus{border-color:#7c3aed!important;box-shadow:0 0 0 1px rgba(124,58,237,0.2)!important}
    .stButton>button[kind="primary"]{background:#7c3aed!important;border:none!important;border-radius:8px!important;color:#fff!important;font-weight:600!important;font-family:'Inter',sans-serif!important;transition:all 0.2s!important}
    .stButton>button[kind="primary"]:hover{background:#6d28d9!important;box-shadow:0 0 20px rgba(124,58,237,0.2)!important}
    .stButton>button[kind="secondary"],.stButton>button:not([kind="primary"]){background:#18181b!important;border:1px solid #27272a!important;border-radius:8px!important;color:#a1a1aa!important;font-family:'Inter',sans-serif!important}
    [data-testid="stSidebar"] .stSelectbox>div>div{background:#111116!important;border:1px solid #1c1c22!important;border-radius:8px!important}
    #MainMenu{visibility:hidden}footer{visibility:hidden}
    .stDataFrame{border-radius:10px;overflow:hidden}
    .evt-feed{max-height:300px;overflow-y:auto;padding:4px}
    </style>
    """)

def ast_to_text(node, indent=""):
    if node is None:
        return ""
    from compiler.utils import _get_children, _get_node_detail, NODE_LABELS
    node_type = type(node).__name__
    label = NODE_LABELS.get(node_type, node_type)
    detail = _get_node_detail(node)
    text = f"{indent}└─ {label}"
    if detail:
        text += f" ({detail})"
    text += "\n"
    for child in _get_children(node):
        text += ast_to_text(child, indent + "    ")
    return text

def get_pipeline_data(code):
    from compiler.lexer import preprocess_source, tokenize
    from compiler.parser import parse
    from compiler.interpreter import Interpreter
    from compiler.errors import MemeGGExit
    
    phases = []
    
    # 1. Source
    phases.append({"id": "source", "title": "📥 Source Code", "color": "#6b7280", "status": "ok", "content": code, "type": "code"})
    
    # 2. Preprocess
    prep_code = ""
    try:
        prep_code = preprocess_source(code)
        phases.append({"id": "prep", "title": "🔤 Preprocessing Phase", "color": "#14b8a6", "status": "ok", "content": prep_code, "type": "code"})
    except Exception as e:
        phases.append({"id": "prep", "title": "🔤 Preprocessing Phase", "color": "#14b8a6", "status": "error", "content": f"💀 {e}", "type": "error"})
        return phases
        
    # 3. Tokenize
    tokens = []
    try:
        tokens = tokenize(code)
        tok_data = [{"Token #": i, "Type": t.type, "Value": t.value, "Line": t.lineno} for i, t in enumerate(tokens)]
        phases.append({"id": "lex", "title": "🪙 Lexical Analysis Phase", "color": "#3b82f6", "status": "ok", "content": tok_data, "type": "tokens"})
    except Exception as e:
        phases.append({"id": "lex", "title": "🪙 Lexical Analysis Phase", "color": "#3b82f6", "status": "error", "content": f"💀 {e}", "type": "error"})
        return phases
        
    # 4. Parse
    ast = None
    try:
        ast = parse(code)
        text_ast = ast_to_text(ast)
        phases.append({"id": "parse", "title": "🌳 Syntax Analysis Phase", "color": "#22c55e", "status": "ok", "content": text_ast, "type": "code"})
    except Exception as e:
        phases.append({"id": "parse", "title": "🌳 Syntax Analysis Phase", "color": "#22c55e", "status": "error", "content": f"💀 {e}", "type": "error"})
        return phases
        
    # 5. Interpret & 6. Output
    events = []
    output = ""
    try:
        interp = Interpreter()
        res = interp.interpret(ast)
        events = res["events"]
        output = res["output"]
        phases.append({"id": "sem", "title": "⚙️ Semantic Analysis Phase", "color": "#f97316", "status": "ok", "content": events, "type": "events"})
        phases.append({"id": "out", "title": "📤 Output Phase", "color": "#a855f7", "status": "ok", "content": output, "type": "output"})
    except MemeGGExit:
        events = getattr(interp, 'events', [])
        phases.append({"id": "sem", "title": "⚙️ Semantic Analysis Phase", "color": "#f97316", "status": "ok", "content": events, "type": "events"})
        output = "\n".join(getattr(interp, 'output', []))
        phases.append({"id": "out", "title": "📤 Output Phase", "color": "#a855f7", "status": "gg", "content": output, "type": "output"})
    except Exception as e:
        events = getattr(interp, 'events', [])
        if events:
            phases.append({"id": "sem", "title": "⚙️ Semantic Analysis Phase", "color": "#f97316", "status": "ok", "content": events, "type": "events"})
        phases.append({"id": "err", "title": "❌ Runtime Error", "color": "#ef4444", "status": "error", "content": f"💀 {e}", "type": "error"})
        
    return phases

def compile_and_run(code):
    if not code.strip():
        return {"output":"","status":"error","error":"No code provided. Write something, bestie! ✍️","error_type":"empty","events":[],"aura_change":-100,"ast_dot":None}
    try:
        ast = parse(code)
        dot_string = ast_to_dot(ast)
        interp = Interpreter()
        result = interp.interpret(ast)
        return {"output":result["output"],"status":"success","events":result["events"],"ast_dot":dot_string,"aura_change":_aura(code),"error":None,"error_type":None}
    except MemeGGExit:
        try:
            ast=parse(code);dot_string=ast_to_dot(ast)
            interp=Interpreter();result=interp.interpret(ast)
            return {"output":result["output"],"status":"gg","events":result["events"],"ast_dot":dot_string,"aura_change":500,"error":None,"error_type":None}
        except:
            return {"output":"gg","status":"gg","events":[{"type":"gg","message":"gg 🎮"}],"ast_dot":None,"aura_change":500,"error":None,"error_type":None}
    except MemeLangError as e:
        try: ast=parse(code);dot_string=ast_to_dot(ast)
        except: dot_string=None
        return {"output":"","status":"error","error":str(e),"error_type":e.meme_type,"events":[],"ast_dot":dot_string,"aura_change":-1000}
    except Exception as e:
        return {"output":"","status":"error","error":f"💀 {e}","error_type":"unknown","events":[],"ast_dot":None,"aura_change":-500}

def _aura(code):
    a=100+len(code.strip().split('\n'))*10
    for kw,b in {'mission':200,'letHimCook':150,'vibeCheck':100,'lockedIn':50,'ratio':150,'caught':200,'rizz':100,'based':100}.items():
        if kw in code: a+=b
    if '💀' in code or '//' in code: a+=100
    return a

def _check_ach(code, status, events):
    new=[]
    evt_types = [e.get("type","") for e in events]
    checks = [
        ("first_compile", st.session_state.compile_count==1, "🏆 First Compile"),
        ("first_success", status in ("success","gg"), "✅ Clean Code"),
        ("first_function", "mission" in code or "sigma" in code, "🚀 Mission Started"),
        ("first_loop", "letHimCook" in code or "cookBro" in code, "🍳 Let Him Cook"),
        ("err_vet", st.session_state.error_count>=5, "💀 Skill Issue Veteran"),
        ("aura5k", st.session_state.aura>=5000, "👑 Aura Master"),
        ("delusional", "delulu" in evt_types, "🎲 Delusional"),
        ("based_dict", "based" in evt_types, "📦 Based"),
        ("caught_4k", "caught" in evt_types, "🛡️ Caught in 4K"),
        ("real_one", "noCap_pass" in evt_types, "✅ Real One"),
        ("pipeline", any("ate" in code for _ in [1]), "🔗 Pipeline Sigma"),
        ("math_rizz", "rizz" in evt_types, "📐 Math Rizz"),
        ("for_ratio", "ratio" in evt_types, "🔁 For the Ratio"),
        ("sheesh5", evt_types.count("sheesh")>=5, "💥 Sheesh Moment"),
        ("slay_escape", "slay" in evt_types, "🏃 Slay to Escape"),
        ("periodt_w", "periodt" in code, "🧘 Periodt Warrior"),
        ("main_char", "main_character" in evt_types, "🏆 Main Character"),
        ("stone_cold", st.session_state.error_count==0 and st.session_state.compile_count>=10, "🗿 Stone Cold"),
        ("overcook", "infinite_loop" in evt_types, "🔥 Let Him Overcook"),
        ("galaxy", len(code.strip().split('\n'))>=50, "🧠 Galaxy Brain"),
    ]
    for key,cond,title in checks:
        if cond and key not in st.session_state.achievements:
            st.session_state.achievements.add(key)
            new.append(title)
    return new

def main():
    inject_css()
    st.html(ANIMATION_CSS)

    st.html("""<div class="hero ml-hero-anim">
        <h1>MemeLang IDE</h1>
        <p class="sub">The Brainrot Edition v2.0 — write code that speaks fluent internet.</p>
        <span class="tag">🛰️ v2.0 · 40+ Keywords · Web Audio · Animations</span>
    </div>""")

    with st.sidebar:
        st.markdown("## 🎮 Control Panel")
        aura=st.session_state.aura;pct=min(max(aura/10000*100,0),100)
        st.html(f'<div class="aura-box"><div class="aura-lbl">⚡ AURA POINTS</div><div class="aura-val"><span class="purple">{aura:,}</span></div><div class="aura-track"><div class="aura-fill" style="width:{pct}%"></div></div></div>')
        c1,c2=st.columns(2)
        with c1: st.html(f'<div class="s-box"><div class="s-lbl">COMPILES</div><div class="s-num">{st.session_state.compile_count}</div></div>')
        with c2: st.html(f'<div class="s-box"><div class="s-lbl">ERRORS</div><div class="s-num" style="color:#fca5a5">{st.session_state.error_count}</div></div>')
        # Aura float
        ac=st.session_state.last_aura_change
        if ac!=0: st.html(get_aura_float_html(ac))
        st.markdown("---")
        st.session_state.pipeline_mode = st.toggle("🔗 Phase Pipeline Mode", value=st.session_state.get("pipeline_mode", False))
        st.session_state.sounds_on = st.toggle("🔊 Sound Effects", value=st.session_state.sounds_on)
        st.markdown("---")
        st.markdown("### 📁 Sample Programs")
        sel=st.selectbox("Load:",["—"]+list(SAMPLES.keys()),label_visibility="collapsed")
        if st.session_state.achievements:
            st.markdown("---");st.markdown("### 🏆 Achievements")
            for a in st.session_state.achievements:
                st.html(f'<div class="ach">{a}</div>')
        st.markdown("---")
        with st.expander("📖 Language Reference",expanded=False):
            for kw,(title,desc,ex) in KEYWORD_REF.items():
                st.html(f'<div class="kw"><div class="kw-n">{kw}</div><div class="kw-d">{title} — {desc}</div><div class="kw-e">{ex}</div></div>')

    default_code=SAMPLES.get(sel,"") if sel!="—" else '💀 Welcome to MemeLang v2.0!\n\nyap("Hello, World!")\ngg\n'
    t1,t2,t3,t4=st.tabs(["💻 Code Editor","🌳 AST Viewer","🔄 Translator","📖 Documentation"])

    with t1:
        ce,co=st.columns([1,1],gap="medium")
        with ce:
            st.markdown("### ✍️ Write your MemeLang code")
            code=st.text_area("e",value=default_code,height=420,label_visibility="collapsed",placeholder="💀 Start typing MemeLang here...")
            b1,b2=st.columns(2)
            with b1: run=st.button("▶  Run",width='stretch',type="primary")
            with b2:
                if st.button("✕  Clear",width='stretch'):
                    for k in ["last_output","last_status","last_error","last_events","last_ast_dot","last_aura_change"]:
                        st.session_state[k]="" if k=="last_output" else 0 if k=="last_aura_change" else None if k!="last_events" else []
                    st.rerun()
        if run and code.strip():
            st.session_state.compile_count+=1
            r=compile_and_run(code)
            st.session_state.last_output=r["output"];st.session_state.last_status=r["status"]
            st.session_state.last_error=r.get("error");st.session_state.last_events=r.get("events",[])
            st.session_state.last_ast_dot=r.get("ast_dot")
            aura_change=r.get("aura_change",0);st.session_state.last_aura_change=aura_change
            st.session_state.aura=max(0,st.session_state.aura+aura_change)
            if r["status"]=="error": st.session_state.error_count+=1
            else: st.session_state.success_count+=1
            for msg in _check_ach(code,r["status"],r.get("events",[])): st.toast(msg)
            
            if st.session_state.get("pipeline_mode"):
                st.session_state.pipeline_data = get_pipeline_data(code)
                st.session_state.pipeline_run_start = True
                
            st.rerun()
        with co:
            if st.session_state.get("pipeline_mode"):
                st.html('<div class="sec-label">🔗 Compiler Pipeline</div>')
                data = st.session_state.get("pipeline_data", [])
                if not data:
                    st.html('<div class="wait"><div class="ic">🔗</div><div class="wm">Pipeline Ready</div><div class="ws">Hit ▶ Run to step through phases</div></div>')
                else:
                    is_start = st.session_state.get("pipeline_run_start", False)
                    def color_token(row):
                        typ = row['Type']
                        if typ in ['NUMBER', 'STRING', 'BOOLEAN', 'NULL']: c = '#4ade80'
                        elif typ == 'IDENTIFIER': c = '#ffffff'
                        elif typ in ['PLUS', 'MINUS', 'TIMES', 'DIVIDE', 'MODULO', 'ASSIGN', 'LT', 'GT', 'LTE', 'GTE', 'BE', 'NOBE', 'LPAREN', 'RPAREN', 'LBRACE', 'RBRACE', 'LBRACKET', 'RBRACKET', 'COMMA', 'COLON']: c = '#fb923c'
                        else: c = '#c084fc'
                        return [f'color: {c}'] * len(row)
                        
                    for phase in data:
                        header_html = f"<div style='border-left: 4px solid {phase['color']}; padding: 6px 10px; margin-bottom: 5px; border-radius: 4px; color: {phase['color']}; font-weight: 600; background: {phase['color']}20;'>{phase['title']}</div>"
                        with st.expander(phase['title'], expanded=True):
                            st.html(header_html)
                            if phase['type'] == 'code':
                                st.code(phase['content'], language="text" if phase['id']=="parse" else "javascript")
                            elif phase['type'] == 'tokens':
                                df = pd.DataFrame(phase['content'])
                                st.dataframe(df.style.apply(color_token, axis=1), use_container_width=True, hide_index=True)
                            elif phase['type'] == 'events':
                                if not phase['content']:
                                    st.info("No events.")
                                else:
                                    st.html(f'<div class="evt-feed">{"".join(get_event_html(e) for e in phase["content"])}</div>')
                                    if is_start and st.session_state.sounds_on:
                                        import streamlit.components.v1 as components
                                        js_code = get_sound_js_for_events(phase["content"], play_fahhhh=any(e.get("type")=="gg" for e in phase["content"]))
                                        if js_code: components.html(js_code, height=0, width=0)
                            elif phase['type'] == 'output':
                                st.code(phase['content'] if phase['content'] else "No output", language="text")
                            elif phase['type'] == 'error':
                                st.error(phase['content'])
                                if is_start and st.session_state.sounds_on:
                                    st.html("<script>setTimeout(()=>{if(_mlSounds&&_mlSounds.skill_issue)_mlSounds.skill_issue()},200);</script>")
                        if is_start: time.sleep(0.4)
                    if is_start: st.session_state.pipeline_run_start = False
            else:
                st.html('<div class="sec-label">📺 Output</div>')
                status=st.session_state.last_status
                events=st.session_state.last_events or []
                if status=="success":
                    st.html('<div class="status-ok">✓ Compiled successfully</div>')
                    lines=st.session_state.last_output.split('\n') if st.session_state.last_output else []
                    lh=''.join(f'<div class="term-line" style="animation-delay:{i*0.1}s"><span class="t-p">❯ </span>{l}</div>' for i,l in enumerate(lines)) if lines else '<div class="term-line t-dim">No output</div>'
                    st.html(f'<div class="term"><div class="term-bar"><div class="term-dot dot-r"></div><div class="term-dot dot-y"></div><div class="term-dot dot-g"></div><span class="term-name">output</span></div><div class="term-body">{lh}</div></div>')
                    if events:
                        st.html('<div class="sec-label" style="margin-top:16px">📡 Events</div>')
                        evts_html=''.join(get_event_html(e) for e in events)
                        st.html(f'<div class="evt-feed">{evts_html}</div>')
                    st.html(get_reaction_html())
                    if st.session_state.sounds_on and events:
                        import streamlit.components.v1 as components
                        play_fb = any(e.get("type")=="gg" for e in events)
                        js_code = get_sound_js_for_events(events, play_fahhhh=play_fb)
                        if js_code:
                            components.html(js_code, height=0, width=0)
                elif status=="gg":
                    st.html('<div class="status-gg"><h2>🎮 GG</h2><p>Program exited successfully. Well played.</p></div>')
                    if st.session_state.sounds_on and events:
                        import streamlit.components.v1 as components
                        js_code = get_sound_js_for_events(events, play_fahhhh=True)
                        if js_code:
                            components.html(js_code, height=0, width=0)
                    out=st.session_state.last_output
                    if out and out.strip() and out!="gg":
                        ll=[l for l in out.split('\n') if l.strip()]
                        lh=''.join(f'<div class="term-line" style="animation-delay:{i*0.1}s"><span class="t-p">❯ </span>{l}</div>' for i,l in enumerate(ll))
                        st.html(f'<div class="term"><div class="term-bar"><div class="term-dot dot-r"></div><div class="term-dot dot-y"></div><div class="term-dot dot-g"></div><span class="term-name">output</span></div><div class="term-body">{lh}</div></div>')
                    if events:
                        st.html('<div class="sec-label" style="margin-top:16px">📡 Events</div>')
                        evts_html=''.join(get_event_html(e) for e in events)
                        st.html(f'<div class="evt-feed">{evts_html}</div>')
                    st.html(get_reaction_html())
                    if st.session_state.sounds_on and events:
                        st.html(get_sound_js_for_events(events))
                        st.html("<script>setTimeout(()=>{if(_mlSounds&&_mlSounds.fahhhh)_mlSounds.fahhhh()},800);</script>")
                elif status=="error":
                    st.html('<div class="w-flash"></div><div class="w-txt">WASTED</div>')
                    err=st.session_state.last_error or "Unknown error"
                    st.html(f'<div class="status-err"><div class="err-title">💀 Skill Issue Detected</div><div class="err-msg">{err}</div><div class="err-aura"><span>-1000</span> aura</div></div>')
                    if st.session_state.sounds_on:
                        st.html("<script>setTimeout(()=>{if(_mlSounds&&_mlSounds.skill_issue)_mlSounds.skill_issue()},200);</script>")
                else:
                    st.html('<div class="wait"><div class="ic">🛰️</div><div class="wm">Waiting for code...</div><div class="ws">Hit ▶ Run to compile and execute</div></div>')

    with t2:
        st.html('<div class="sec-label">🌳 Abstract Syntax Tree</div>')
        if st.session_state.last_ast_dot:
            try: st.graphviz_chart(st.session_state.last_ast_dot,width='stretch')
            except Exception as e:
                st.error(f"Render error: {e}");st.code(st.session_state.last_ast_dot,language="dot")
        else:
            st.html('<div class="wait"><div class="ic">🌳</div><div class="wm">No AST yet</div><div class="ws">Run code to see the syntax tree</div></div>')

    with t3:
        st.html('<div class="sec-label">🔄 Translator</div>')
        direction=st.radio("Direction:",["MemeLang → Python","Python → MemeLang"],horizontal=True)
        c1,c2=st.columns(2)
        with c1:
            lbl="MemeLang" if "→ Python" in direction else "Python"
            st.html(f'<div class="tr-lbl">📝 {lbl} Input</div>')
            dsrc='lowkey x = 10\nvibeCheck (x > 5) {\n    yap("x is big fr")\n}\ngg' if "→ Python" in direction else 'x = 10\nif x > 5:\n    print("x is big")\nexit(0)'
            src=st.text_area("s",value=dsrc,height=280,label_visibility="collapsed",key="tsrc")
        tb=st.button("🔄 Translate",width='stretch',type="primary")
        with c2:
            olbl="Python" if "→ Python" in direction else "MemeLang"
            st.html(f'<div class="tr-lbl">📄 {olbl} Output</div>')
            if tb and src:
                try:
                    out=memelang_to_python(src) if "→ Python" in direction else python_to_memelang(src)
                    st.code(out,language="python")
                except Exception as e: st.error(f"Error: {e}")
            else: st.info("Click Translate to convert")

    with t4:
        st.html('<div class="sec-label">📖 Language Specification</div>')
        st.markdown("**MemeLang v2.0 — The Brainrot Edition**")
        st.markdown("---")
        st.markdown("##### Keywords & Built-ins")
        st.dataframe([{"Keyword":k,"Type":v[0],"Description":v[1],"Example":v[2]} for k,v in KEYWORD_REF.items()],width='stretch',hide_index=True)
        st.markdown("---")
        st.markdown("##### Example")
        st.code(SAMPLES["🔗 ate Pipeline"],language="javascript")
        st.markdown("---")
        st.markdown("##### How It Works")
        st.markdown("""
1. **Lexer** — Scans code into tokens (supports 40+ keywords + aliases)
2. **Parser** — Builds an AST from token stream (PLY Yacc)
3. **Interpreter** — Walks the AST and executes each node
4. **Output** — Results displayed with animations, events trigger sounds

Built with **PLY (Python Lex-Yacc)** · Web Audio API · CSS Animations.
        """)

if __name__ == "__main__":
    main()
