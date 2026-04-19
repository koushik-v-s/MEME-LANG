"""
MemeLang Sound System — Web Audio API sound generators as JS strings.
Each function returns a JavaScript snippet that plays a sound via Web Audio API.
"""

def get_sound_js_for_events(events, play_fahhhh=False):
    """Generate JS to play sounds in the parent Streamlit window context."""
    if not events and not play_fahhhh:
        return ""
        
    calls = []
    if events:
        for evt in events:
            t = evt.get("type", "")
            if t in ('yap','loop_start','loop_end','infinite_loop','skill_issue','gg',
                     'sheesh','slay','noCap_fail','noCap_pass','rizz','delulu',
                     'caught','fumbled','ratio','based','main_character','bussin','ratiod'):
                calls.append(f"setTimeout(()=>_mlSounds['{t}'](), {len(calls)*300});")
                
    if play_fahhhh:
        calls.append("setTimeout(()=>_mlSounds['fahhhh'](), 800);")
        
    if not calls:
        return ""

    js_code = f"""
    <script>
    try {{
        // Inject script into parent to bypass iframe autoplay restrictions
        const parentDoc = window.parent.document;
        const scriptId = 'ml-sounds-script';
        
        let script = parentDoc.getElementById(scriptId);
        if (!script) {{
            script = parentDoc.createElement('script');
            script.id = scriptId;
            script.innerHTML = `
                window._mlCtx = window._mlCtx || new (window.AudioContext || window.webkitAudioContext)();
                window._mlBeep = function(freq,dur,type='sine',vol=0.3) {{
                    const o=window._mlCtx.createOscillator(),g=window._mlCtx.createGain();
                    o.connect(g);g.connect(window._mlCtx.destination);
                    o.type=type;o.frequency.setValueAtTime(freq,window._mlCtx.currentTime);
                    g.gain.setValueAtTime(vol,window._mlCtx.currentTime);
                    g.gain.exponentialRampToValueAtTime(0.001,window._mlCtx.currentTime+dur);
                    o.start();o.stop(window._mlCtx.currentTime+dur);
                }};
                window._mlSweep = function(f1,f2,dur,type='sine',vol=0.3) {{
                    const o=window._mlCtx.createOscillator(),g=window._mlCtx.createGain();
                    o.connect(g);g.connect(window._mlCtx.destination);
                    o.type=type;o.frequency.setValueAtTime(f1,window._mlCtx.currentTime);
                    o.frequency.linearRampToValueAtTime(f2,window._mlCtx.currentTime+dur);
                    g.gain.setValueAtTime(vol,window._mlCtx.currentTime);
                    g.gain.exponentialRampToValueAtTime(0.001,window._mlCtx.currentTime+dur);
                    o.start();o.stop(window._mlCtx.currentTime+dur);
                }};
                window._mlSounds = {{
                    yap:()=>window._mlBeep(200,0.2,'sine',0.25),
                    loop_start:()=>window._mlSweep(200,600,0.5,'sawtooth',0.15),
                    loop_end:()=>window._mlBeep(880,0.3,'sine',0.25),
                    infinite_loop:()=>{{window._mlBeep(400,0.15,'square',0.3);setTimeout(()=>window._mlBeep(600,0.15,'square',0.3),200);setTimeout(()=>window._mlBeep(400,0.15,'square',0.3),400);}},
                    skill_issue:()=>{{[400,350,300,200].forEach((f,i)=>setTimeout(()=>window._mlBeep(f,0.3,'sine',0.25),i*300));}},
                    gg:()=>{{[523,659,784].forEach((f,i)=>setTimeout(()=>window._mlBeep(f,0.4,'sine',0.3),i*200));}},
                    sheesh:()=>window._mlSweep(100,800,0.4,'sawtooth',0.25),
                    slay:()=>{{const b=window._mlCtx.createBufferSource(),buf=window._mlCtx.createBuffer(1,window._mlCtx.sampleRate*0.1,window._mlCtx.sampleRate),d=buf.getChannelData(0);for(let i=0;i<d.length;i++)d[i]=(Math.random()*2-1)*Math.exp(-i/d.length*5);b.buffer=buf;const g=window._mlCtx.createGain();b.connect(g);g.connect(window._mlCtx.destination);g.gain.setValueAtTime(0.4,window._mlCtx.currentTime);b.start();}},
                    noCap_fail:()=>window._mlBeep(150,0.5,'square',0.3),
                    noCap_pass:()=>window._mlBeep(660,0.2,'sine',0.2),
                    rizz:()=>{{[440,550,660,770,880].forEach((f,i)=>setTimeout(()=>window._mlBeep(f,0.15,'sine',0.2),i*100));}},
                    delulu:()=>window._mlBeep(300+Math.random()*700,0.15,'sine',0.25),
                    caught:()=>{{[200,250,300].forEach((f,i)=>setTimeout(()=>window._mlBeep(f,0.3,'triangle',0.15),i*100));}},
                    fumbled:()=>window._mlSweep(300,100,0.4,'sine',0.25),
                    ratio:()=>window._mlBeep(440,0.1,'square',0.15),
                    based:()=>window._mlBeep(330,0.2,'triangle',0.2),
                    main_character:()=>{{[523,659,784,1047].forEach((f,i)=>setTimeout(()=>window._mlBeep(f,0.3,'sine',0.25),i*150));}},
                    bussin:()=>window._mlBeep(500,0.15,'sine',0.2),
                    ratiod:()=>window._mlSweep(500,200,0.3,'sine',0.2),
                    fahhhh:()=>window._mlSweep(80,40,1.5,'sine',0.4)
                }};
            `;
            parentDoc.body.appendChild(script);
        }}
        
        // Ensure AudioContext is resumed before playing
        if (window.parent._mlCtx && window.parent._mlCtx.state === 'suspended') {{
            window.parent._mlCtx.resume();
        }}
        
        // Run the calls in parent context
        const playScript = parentDoc.createElement('script');
        playScript.innerHTML = `
        try {{
            {''.join(calls)}
        }} catch(e) {{ console.error("Sound play error: " + e); }}
        `;
        parentDoc.body.appendChild(playScript);
        
        // Cleanup the temporary play script
        setTimeout(() => {{ if(playScript.parentNode) playScript.parentNode.removeChild(playScript); }}, 2000);
        
    }} catch(e) {{ 
        console.error("MemeLang Sound Injection Error: ", e); 
    }}
    </script>
    """
    return js_code

