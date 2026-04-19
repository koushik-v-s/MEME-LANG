"""MemeLang CSS Animations — injected via st.html()"""
import random

ANIMATION_CSS = """
<style>
@keyframes ml-typewriter{from{width:0}to{width:100%}}
@keyframes ml-slidein{from{opacity:0;transform:translateX(-20px)}to{opacity:1;transform:translateX(0)}}
@keyframes ml-pulse-green{0%,100%{box-shadow:0 0 0 rgba(34,197,94,0)}50%{box-shadow:0 0 15px rgba(34,197,94,0.3)}}
@keyframes ml-pulse-orange{0%,100%{background:rgba(249,115,22,0.08)}50%{background:rgba(249,115,22,0.2)}}
@keyframes ml-shake{0%,100%{transform:translateX(0)}20%,60%{transform:translateX(-4px)}40%,80%{transform:translateX(4px)}}
@keyframes ml-rainbow{0%{border-color:#ef4444}17%{border-color:#f59e0b}33%{border-color:#22c55e}50%{border-color:#06b6d4}67%{border-color:#6366f1}83%{border-color:#a855f7}100%{border-color:#ef4444}}
@keyframes ml-flash-red{0%,100%{background:rgba(239,68,68,0.05)}50%{background:rgba(239,68,68,0.25)}}
@keyframes ml-bounce{0%{transform:scale(0)}50%{transform:scale(1.2)}100%{transform:scale(1)}}
@keyframes ml-confetti-fall{0%{transform:translateY(-100vh) rotate(0deg);opacity:1}100%{transform:translateY(100vh) rotate(720deg);opacity:0}}
@keyframes ml-float-up{0%{opacity:1;transform:translateY(0)}100%{opacity:0;transform:translateY(-40px)}}
@keyframes ml-glow-purple{0%,100%{text-shadow:0 0 10px #a78bfa,0 0 20px rgba(167,139,250,0.3)}50%{text-shadow:0 0 20px #a78bfa,0 0 40px rgba(167,139,250,0.5)}}
@keyframes ml-hero-pulse{0%,100%{transform:scale(1)}50%{transform:scale(1.05)}}
@keyframes ml-scanline{0%{transform:translateY(-100%)}100%{transform:translateY(100%)}};
@keyframes ml-shimmer{0%{background-position:0% 0%}100%{background-position:0% 200%}}
@keyframes ml-pop{0%{transform:translate(-50%,-50%) scale(0.5);opacity:0}40%{transform:translate(-50%,-50%) scale(2);opacity:1}100%{transform:translate(-50%,-50%) scale(1.5);opacity:0}}
@keyframes ml-btn-success{0%,100%{box-shadow:none}50%{box-shadow:0 0 20px rgba(34,197,94,0.5)}}
.ml-evt{animation:ml-slidein 0.3s ease-out;padding:8px 14px;border-radius:8px;margin:4px 0;font-size:0.82rem;border:1px solid #1c1c22;background:#111116}
.ml-evt-yap{border-left:3px solid #22c55e;animation:ml-slidein 0.3s ease-out,ml-pulse-green 1s ease}
.ml-evt-loop{border-left:3px solid #f97316;animation:ml-slidein 0.3s ease-out,ml-pulse-orange 1.5s ease infinite}
.ml-evt-loop-end{border-left:3px solid #22c55e}.ml-evt-loop-end::after{content:'✓';animation:ml-bounce 0.5s ease}
.ml-evt-error{border-left:3px solid #ef4444;animation:ml-slidein 0.3s ease-out,ml-shake 0.4s ease-in-out}
.ml-evt-gg{border-left:3px solid #7c3aed;position:relative;overflow:hidden}
.ml-evt-sheesh{border-left:3px solid #06b6d4;animation:ml-slidein 0.3s ease-out,ml-rainbow 1s linear}
.ml-evt-infinite{border-left:3px solid #ef4444;animation:ml-slidein 0.3s ease-out,ml-flash-red 0.3s ease 3}
.ml-evt-rizz{border-left:3px solid #a855f7}
.ml-evt-caught{border-left:3px solid #8b5cf6}
.ml-evt-fumbled{border-left:3px solid #f59e0b}
.ml-evt-ratio{border-left:3px solid #7c3aed}
.ml-evt-assert{border-left:3px solid #22c55e}
.ml-evt-delulu{border-left:3px solid #ec4899}
.ml-evt-main{border-left:3px solid #7c3aed}
.ml-aura-glow{animation:ml-glow-purple 2s ease-in-out infinite}
.ml-hero-anim::before{animation:ml-hero-pulse 4s ease-in-out infinite !important}
.ml-float-aura{position:fixed;top:50%;left:50%;font-weight:700;font-size:1.2rem;z-index:9999;pointer-events:none;animation:ml-float-up 1.5s ease-out forwards}
.ml-reaction{position:fixed;top:50%;left:50%;transform:translate(-50%,-50%);font-size:6rem;z-index:10001;pointer-events:none;animation:ml-pop 1.5s ease-out forwards}
.ml-reaction-bg{position:fixed;top:0;left:0;width:100vw;height:100vh;background:rgba(0,0,0,0.3);z-index:10000;pointer-events:none;animation:w-fade 1.5s ease-out forwards}
.ml-scanline{position:fixed;top:0;left:0;width:100%;height:100%;background:repeating-linear-gradient(0deg,transparent,transparent 2px,rgba(255,255,255,0.02) 2px,rgba(255,255,255,0.02) 4px);pointer-events:none;z-index:1;animation:ml-scanline 8s linear infinite;opacity:0.5}
</style>
"""

def get_event_html(evt):
    """Generate styled HTML for a single event card."""
    t = evt.get("type","")
    msg = evt.get("message","")
    cls_map = {
        'yap':'ml-evt-yap','loop_start':'ml-evt-loop','loop_end':'ml-evt-loop-end',
        'infinite_loop':'ml-evt-infinite','skill_issue':'ml-evt-error','fumbled':'ml-evt-fumbled',
        'gg':'ml-evt-gg','sheesh':'ml-evt-sheesh','slay':'ml-evt-error',
        'noCap_fail':'ml-evt-error','noCap_pass':'ml-evt-assert','rizz':'ml-evt-rizz',
        'delulu':'ml-evt-delulu','caught':'ml-evt-caught','ratio':'ml-evt-ratio',
        'based':'ml-evt-assert','main_character':'ml-evt-main','bussin':'ml-evt-yap',
        'ratiod':'ml-evt-error',
    }
    cls = cls_map.get(t, 'ml-evt')
    return f'<div class="ml-evt {cls}">{msg}</div>'

def get_reaction_html():
    """Generate meme reaction overlay HTML."""
    emojis = ["🗿","💀","😭","🔥","⚡","👑","🫡","🤌","😤","🧠"]
    emoji = random.choice(emojis)
    return f'<div class="ml-reaction-bg"></div><div class="ml-reaction">{emoji}</div>'

def get_aura_float_html(change):
    """Generate floating aura change tooltip."""
    if change > 0:
        return f'<div class="ml-float-aura" style="color:#22c55e">+{change} aura ✨</div>'
    elif change < 0:
        return f'<div class="ml-float-aura" style="color:#ef4444">{change} aura 💀</div>'
    return ""
