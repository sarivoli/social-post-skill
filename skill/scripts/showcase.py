"""Glass "screen showcase" scenes for animate.py: clean product UI instead of flat screenshots.

A scene with a "showcase" key is drawn as live HTML (sharp at any zoom), in a glass
window that tilts in 3D, with a headline that builds word by word, a cursor that
clicks, a lifted focus element and a soft hand-over to the next scene.
Spec and art direction: ../references/screen-showcase.md.
"""
import html
import json

THEMES = ("light", "dark")
MOTIONS = ("tilt-left", "tilt-right", "rise", "push", "swing")
UI_TYPES = ("prompt", "choices", "table", "post", "thread", "list", "terminal", "image", "gallery", "phone")


def esc(s):
    return html.escape(str(s if s is not None else ""))


def _mark(text):
    """*word* -> accent gradient inside UI text."""
    return "".join(f"<em>{p}</em>" if i % 2 else p for i, p in enumerate(esc(text).split("*")))


def title_html(title, highlight):
    hl = set((highlight or "").split())
    out = []
    for line in str(title or "").split("\n"):
        words = [f'<span class="gw{" hl" if w in hl else ""}">{esc(w)}</span>' for w in line.split()]
        out.append(" ".join(words))
    return "<br>".join(out)


def backdrop(theme, accent):
    """The shared background: comic scenes in the glass look sit on the same one."""
    return f'<div class="gs-root {theme}" style="--ga:{esc(accent)}"><div class="gbg"><i></i><i></i><i></i></div></div>'


def head_html(title, highlight, start, dur, kicker="", sub=""):
    """The one headline style used by every scene of a glass video."""
    k = f'<div class="gkick">{esc(kicker)}</div>' if kicker else ""
    s = f'<p class="gsub">{esc(sub)}</p>' if sub else ""
    return f'<div class="ghead" data-st="{start:.3f}" data-dur="{dur:.3f}">{k}<h3>{title_html(title, highlight)}</h3>{s}</div>'


def _window(app, body, cls=""):
    return (f'<div class="gwin {cls}"><div class="gbar"><i></i><i></i><i></i><span>{esc(app)}</span></div>'
            f'<div class="gbody">{body}</div>')


def _focus(i, pick):
    return " data-focus" if i == pick else ""


def ui_html(ui, data_uri, resolve_img):
    """The window (or gallery / phone) for one scene. Items carry data-in (stagger),
    data-type (typewriter) and data-focus (the element the camera and cursor go to)."""
    t = ui.get("type")
    if t not in UI_TYPES:
        raise SystemExit(f"showcase ui type must be one of {', '.join(UI_TYPES)}; got {t!r}")
    app = ui.get("app", "")
    pick = ui.get("focus", ui.get("pick", 0))
    if t == "gallery":
        cards = "".join(
            f'<figure class="gcard"{_focus(i, pick)}><img src="{data_uri(resolve_img(it["src"]))}">'
            f'<figcaption>{esc(it.get("label", ""))}</figcaption></figure>' for i, it in enumerate(ui["items"]))
        return f'<div class="ggal">{cards}</div>'
    if t == "phone":
        return (f'<div class="gphone"><img src="{data_uri(resolve_img(ui["src"]))}">'
                + (f'<div class="gcap" data-focus>{_mark(ui["caption"])}</div>' if ui.get("caption") else "") + '</div>')
    if t == "image":
        box = ""
        if isinstance(ui.get("focus"), list):
            x, y, w, h = ui["focus"]
            box = f'<div class="gspot" data-focus style="left:{x*100}%;top:{y*100}%;width:{w*100}%;height:{h*100}%"></div>'
        return _window(app, f'<div class="gshot"><img src="{data_uri(resolve_img(ui["src"]))}">{box}</div>', "img") + "</div>"
    if t in ("prompt", "terminal"):
        cmds = ui.get("commands") or ([ui["text"]] if ui.get("text") else [])
        body = "".join(f'<div class="gcmd"{_focus(i, 0)}><b>&gt;</b><span data-type>{esc(c)}</span></div>' for i, c in enumerate(cmds))
        body += "".join(f'<div class="gline" data-in><i></i>{_mark(x)}</div>' for x in ui.get("lines", []))
        if ui.get("result"):
            body += f'<div class="gresult" data-in data-focus>{esc(ui["result"])}</div>'
        return _window(app, body, "term") + "</div>"
    head = f'<h4 data-in>{_mark(ui["heading"])}</h4>' if ui.get("heading") else ""
    if t == "choices":
        body = "".join(f'<div class="gopt" data-in{_focus(i, pick)}><u></u>{_mark(o)}</div>' for i, o in enumerate(ui["options"]))
    elif t == "table":
        body = "".join(f'<div class="grow" data-in{_focus(i, pick)}><span>{esc(k)}</span><b>{_mark(v)}</b></div>'
                       for i, (k, v) in enumerate(ui["rows"]))
    elif t == "list":
        body = "".join(f'<div class="grow item" data-in{_focus(i, pick)}><b>{_mark(k)}</b><small>{esc(v)}</small></div>'
                       for i, (k, v) in enumerate(ui["items"]))
    elif t == "thread":
        body = "".join(f'<div class="gtweet" data-in{_focus(i, pick)}><u>{i + 1}</u><p>{_mark(x)}</p></div>'
                       for i, x in enumerate(ui["items"]))
    else:  # post
        body = f'<div class="gwho" data-in><u>{esc(ui.get("author", "Y")[:1])}</u><b>{esc(ui.get("author", "You"))}</b><small>draft</small></div>'
        body += "".join(f'<p class="gpara" data-in{_focus(i, pick)}>{_mark(x)}</p>' for i, x in enumerate(ui["text"]))
    if ui.get("button"):
        body += f'<div class="gbtn" data-in{" data-click" if t != "choices" else ""}>{esc(ui["button"])}</div>'
    return _window(app, head + body, t) + "</div>"


def scene_html(sc, index, start, dur, data_uri, resolve_img, accent="#D81B60", theme="light"):
    """(inner html, sound events) for one showcase scene."""
    sh = sc["showcase"]
    theme = sh.get("theme") or theme
    motion = sh.get("motion") or MOTIONS[index % len(MOTIONS)]
    if theme not in THEMES:
        raise SystemExit(f"showcase theme must be light or dark; got {theme!r}")
    if motion not in MOTIONS:
        raise SystemExit(f"showcase motion must be one of {', '.join(MOTIONS)}; got {motion!r}")
    ui = sh["ui"]
    cursor = sh.get("cursor", ui.get("type") in ("choices", "list", "gallery") or bool(ui.get("button")))
    meta = esc(json.dumps({"st": start, "dur": dur, "motion": motion, "cursor": bool(cursor), "ui": ui["type"]}))
    inner = (f'<div class="gs-root {theme}" data-g="{meta}" style="--ga:{esc(sh.get("accent") or accent)}">'
             '<div class="gbg"><i></i><i></i><i></i></div>'
             + head_html(sh.get("title"), sh.get("highlight"), start, dur, sh.get("kicker"))
             +
             '<div class="gstage"><div class="gexit"><div class="gcam"><div class="genter">'
             + ui_html(ui, data_uri, resolve_img) +
             '</div></div></div></div></div>')
    events = [("whoosh", start + 0.05)]
    if cursor:
        events.append(("pop", start + dur * 0.58))
    return inner, events


CSS = r"""
.scene.gs{animation:gfade .34s ease-out both}
@keyframes gfade{from{opacity:0}to{opacity:1}}
.gs-root,.scene.gl{font-family:"Inter","Helvetica Neue",Arial,sans-serif;--ink:#0E1124;--mut:#5B6178;
 --pane:rgba(255,255,255,.78);--edge:rgba(255,255,255,.95);--soft:rgba(20,24,60,.06);color:var(--ink)}
.gs-root.dark,.scene.gl.dark{--ink:#F4F6FF;--mut:#A4ABCB;--pane:rgba(30,35,62,.72);--edge:rgba(255,255,255,.16);--soft:rgba(255,255,255,.07)}
.gs-root{position:absolute;inset:0;overflow:hidden;background:#F4F5FB}
.gs-root.dark{background:#090B17}
.gsub{margin-top:calc(var(--u)*1.4);font-size:calc(var(--u)*2.8);font-weight:500;color:var(--mut)}
/* comic scenes in the glass look: same background and type, soft surfaces instead of outlines */
.scene.gl .shake{animation:none}
.gx{position:absolute;inset:0}
.scene.gl .char img{filter:drop-shadow(0 calc(var(--u)*1.2) calc(var(--u)*2) rgba(24,32,90,.28))}
.scene.gl .bub{font-size:calc(var(--bs)*1.14);background:var(--pane);color:var(--ink);border:1.5px solid var(--edge);font-weight:600;backdrop-filter:blur(24px);
 box-shadow:0 24px 50px -18px rgba(24,32,90,.35),0 0 40px -10px color-mix(in srgb,var(--ga) 35%,transparent)}
.scene.gl .bub:after{background:var(--pane);border:0}
.scene.gl .bub em,.scene.gl .chip b,.scene.gl .chip em{color:var(--ga);font-style:normal}
.scene.gl .chip{background:var(--pane);color:var(--ink);border:1.5px solid var(--edge);border-radius:99px;font-weight:600;rotate:0deg!important;
 box-shadow:0 18px 34px -16px rgba(24,32,90,.35)}
.scene.gl .sfx{clip-path:none;width:auto;height:auto;padding:calc(var(--u)*1.2) calc(var(--u)*2.6);border-radius:99px;
 background:linear-gradient(120deg,var(--ga),#6D5CFF);box-shadow:0 18px 34px -12px color-mix(in srgb,var(--ga) 60%,transparent)}
.scene.gl .sfx span{color:#fff;-webkit-text-stroke:0;font-weight:800;font-size:calc(var(--u)*2.8);transform:none;display:block}
.scene.gl .bigico{border:0;filter:drop-shadow(0 18px 24px rgba(24,32,90,.3))}
body.glass .logo{border:0;box-shadow:0 8px 22px rgba(24,32,90,.18)}
body.glass .prog{background:linear-gradient(90deg,var(--ga,#D81B60),#6D5CFF)}
.gbg i{position:absolute;width:120vmax;height:120vmax;border-radius:50%;background:radial-gradient(closest-side,var(--c),transparent);opacity:.5}
.gbg i:nth-child(1){--c:var(--ga);left:-60vmax;top:-70vmax;opacity:.30}
.gbg i:nth-child(2){--c:#4C7DFF;right:-62vmax;bottom:-72vmax;opacity:.42}
.gbg i:nth-child(3){--c:#8B5CF6;left:10vw;bottom:-95vmax;opacity:.30}
.ghead{position:absolute;left:5%;right:5%;top:var(--gty);text-align:center;z-index:3}
.ghead h3{font-family:"Inter Display","Inter",sans-serif;font-weight:700;font-size:var(--gts);line-height:1.08;letter-spacing:-.035em}
.gw{display:inline-block}
.gw.hl{background:linear-gradient(100deg,var(--ga),#7C5CFF 60%,#3B82F6);-webkit-background-clip:text;background-clip:text;color:transparent;padding-right:.02em}
.gkick{display:inline-block;margin-bottom:calc(var(--u)*1.4);padding:calc(var(--u)*.6) calc(var(--u)*1.6);border-radius:99px;background:var(--pane);
 border:1px solid var(--edge);box-shadow:0 8px 24px rgba(30,40,90,.10);font-weight:600;font-size:calc(var(--u)*2);color:var(--mut)}
.gstage{position:absolute;left:var(--gsl);right:var(--gsl);top:var(--gst);bottom:var(--gsb)}
.gexit,.gcam,.genter{position:absolute;inset:0;display:flex;align-items:center;justify-content:center}
.gwin{position:relative;width:var(--gww);flex:none;border-radius:26px;background:var(--pane);border:1.5px solid var(--edge);backdrop-filter:blur(30px) saturate(1.4);
 box-shadow:0 50px 90px -30px rgba(24,32,90,.38),0 0 70px -10px color-mix(in srgb,var(--ga) 28%,transparent),inset 0 1px 0 var(--edge);overflow:visible;font-size:27px;line-height:1.42}
.gbar{display:flex;align-items:center;gap:10px;padding:18px 26px;border-bottom:1px solid var(--soft)}
.gbar i{width:14px;height:14px;border-radius:50%;background:#FF5F57}.gbar i+i{background:#FEBC2E}.gbar i+i+i{background:#28C840}
.gbar span{margin-left:14px;font-weight:600;font-size:22px;color:var(--mut)}
.gbody{padding:30px 34px 34px}
.gwin h4{font-size:38px;font-weight:700;letter-spacing:-.025em;margin-bottom:22px;line-height:1.2}
.gwin em,.gcap em{font-style:normal;color:var(--ga)}
.gopt,.gtweet,.grow{position:relative;border-radius:18px;background:var(--soft);border:1.5px solid transparent;margin-top:14px}
.gopt{display:flex;align-items:center;gap:18px;padding:20px 24px;font-weight:600}
.gopt u{flex:none;width:26px;height:26px;border-radius:50%;border:2.5px solid var(--mut);text-decoration:none}
.grow{display:flex;gap:24px;padding:18px 24px;align-items:center}
.grow span{width:32%;color:var(--mut);font-weight:500}.grow b{font-weight:600;flex:1}
.grow small{font-size:20px;font-weight:700;padding:6px 16px;border-radius:99px;background:color-mix(in srgb,var(--ga) 16%,transparent);color:var(--ga)}
.gtweet{display:flex;gap:18px;padding:20px 22px;font-size:24px}
.gtweet u,.gwho u{flex:none;width:42px;height:42px;border-radius:50%;display:grid;place-items:center;text-decoration:none;font-weight:700;font-size:20px;color:#fff;background:linear-gradient(135deg,var(--ga),#6D5CFF)}
.gwho{display:flex;align-items:center;gap:16px;margin-bottom:14px}.gwho small{margin-left:auto;font-size:20px;color:var(--mut);border:1.5px solid var(--soft);border-radius:99px;padding:4px 16px}
.gpara{padding:12px 18px;border-radius:16px;margin-top:8px}
.gbtn{margin:26px 0 0 auto;width:fit-content;padding:16px 34px;border-radius:99px;font-weight:700;color:#fff;background:linear-gradient(120deg,var(--ga),#6D5CFF);box-shadow:0 14px 30px -8px color-mix(in srgb,var(--ga) 60%,transparent)}
.gwin.term .gbody{font-size:27px;padding-bottom:40px}
.gcmd{display:flex;gap:16px;align-items:center;padding:22px 24px;border-radius:18px;background:var(--soft);margin-top:12px;font-weight:600;font-family:"JetBrains Mono","DejaVu Sans Mono",monospace;font-size:24px}
.gcmd b{color:var(--ga)}.gcmd span{display:inline-block;min-width:0;overflow-wrap:anywhere}
.gline{display:flex;align-items:center;gap:16px;margin-top:20px;color:var(--mut);font-weight:500;padding-left:8px}
.gline i{width:12px;height:12px;border-radius:50%;background:#22C55E;box-shadow:0 0 14px #22C55E}
.gresult{margin:28px auto 0;width:fit-content;padding:14px 46px;border-radius:99px;background:rgba(34,197,94,.14);color:#16A34A;font-weight:800;font-size:48px}
.gwin.img{width:var(--gww)}.gwin.img .gbody{padding:14px}.gshot{position:relative;border-radius:14px;overflow:hidden}.gshot img{display:block;width:100%}
.gspot{position:absolute;border-radius:14px;border:3px solid var(--ga);box-shadow:0 0 0 9999px rgba(10,12,30,.42),0 0 30px var(--ga)}
.ggal{position:relative;display:flex;align-items:center;justify-content:center;gap:34px;flex:none;perspective:2000px;transform-style:preserve-3d}
.gcard{margin:0;text-align:center;padding:12px 12px 8px;border-radius:24px;background:var(--pane);border:1.5px solid var(--edge);box-shadow:0 40px 70px -28px rgba(24,32,90,.45)}
.gcard img{display:block;height:var(--gch);border-radius:14px}.gcard figcaption{font-weight:700;font-size:26px;padding-top:8px;color:var(--ink)}
.gphone{position:relative;flex:none;width:440px;height:900px;border-radius:66px;padding:14px;background:linear-gradient(145deg,#2A2D3A,#0B0C12);box-shadow:0 60px 100px -30px rgba(24,32,90,.55)}
.gphone img{width:100%;height:100%;object-fit:cover;border-radius:54px;display:block}
.gphone:before{content:"";position:absolute;left:50%;top:30px;width:120px;height:32px;margin-left:-60px;border-radius:99px;background:#07080C;z-index:2}
.gcap{position:absolute;left:34px;right:34px;bottom:150px;padding:18px;border-radius:22px;background:rgba(10,12,24,.78);backdrop-filter:blur(14px);color:#fff;font-weight:800;font-size:42px;line-height:1.16;text-align:center}
.gcur{position:absolute;width:46px;height:46px;z-index:20;filter:drop-shadow(0 6px 8px rgba(0,0,0,.3));left:0;top:0}
.gring{position:absolute;width:70px;height:70px;margin:-35px;border-radius:50%;border:4px solid var(--ga);z-index:19;opacity:0;left:0;top:0}
"""

# per orientation: title position/size, stage box, window design width, gallery image height
LAYOUT = {
    "wide": {"gty": "5%", "gts": "calc(var(--u)*8)", "gsl": "4%", "gst": "20%", "gsb": "3%", "gww": "920px", "gch": "420px"},
    "tall": {"gty": "10%", "gts": "calc(var(--u)*8.6)", "gsl": "3%", "gst": "23%", "gsb": "9%", "gww": "620px", "gch": "330px"},
    "square": {"gty": "5.5%", "gts": "calc(var(--u)*7.4)", "gsl": "4%", "gst": "21%", "gsb": "3%", "gww": "800px", "gch": "330px"},
}


def layout_vars(W, H):
    return ";".join(f"--{k}:{v}" for k, v in LAYOUT["tall" if H > W else "square" if H == W else "wide"].items())


# Runs once in the page, before the first seek. Every animation uses fill:both and an
# absolute delay, so window.seek(t) can drive them like the CSS ones.
JS = r"""
(()=>{
const EASE='cubic-bezier(.16,1,.3,1)', TOTAL=+document.body.dataset.total*1000;
const A=(el,kf,delay,dur,easing=EASE)=>el&&el.animate(kf,{delay,duration:Math.max(1,dur),easing,fill:'both'});
const pos=(el,root)=>{let x=0,y=0;for(let n=el;n&&n!==root;n=n.offsetParent){x+=n.offsetLeft;y+=n.offsetTop}return [x+el.offsetWidth/2,y+el.offsetHeight/2]};
// background drifts on the global clock, so it stays continuous across scenes
document.querySelectorAll('.gbg i').forEach((b,n)=>{const i=n%3;A(b,[{transform:'translate(0,0)'},{transform:`translate(${[14,-12,9][i]}vmax,${[9,-8,-12][i]}vmax)`},{transform:'translate(0,0)'}],0,TOTAL,'ease-in-out')});
for(const h of document.querySelectorAll('.ghead[data-st]')){
 const st=+h.dataset.st*1000, d=+h.dataset.dur*1000;
 h.querySelectorAll('.gw').forEach((w,i)=>A(w,[{opacity:0,transform:'translateY(.45em)',filter:'blur(14px)'},{opacity:1,transform:'none',filter:'blur(0)'}],st+150+i*85,520));
 A(h.querySelector('.gkick'),[{opacity:0,transform:'translateY(14px)'},{opacity:1,transform:'none'}],st+20,400);
 A(h.querySelector('.gsub'),[{opacity:0},{opacity:1}],st+500,400);
 // the old headline is gone before the next one starts building
 if(st+d<TOTAL-50) A(h,[{opacity:1,transform:'none'},{opacity:0,transform:'translateY(-18px)'}],st+d-170,200,'ease-in');
}
for(const x of document.querySelectorAll('.gx[data-st]')){
 const end=(+x.dataset.st+ +x.dataset.dur)*1000;
 if(end<TOTAL-50) A(x,[{opacity:1,transform:'none',filter:'blur(0px)'},{opacity:0,transform:'translateX(-8%)',filter:'blur(10px)'}],end-60,330,'cubic-bezier(.5,0,.8,.4)');
}
for(const root of document.querySelectorAll('.gs-root[data-g]')){
 const m=JSON.parse(root.dataset.g), st=m.st*1000, d=m.dur*1000, q=s=>root.querySelector(s), all=s=>[...root.querySelectorAll(s)];
 const stage=q('.gstage'), item=q('.genter').firstElementChild, SW=stage.clientWidth, SH=stage.clientHeight;
 if(item.classList.contains('ggal')&&root.offsetHeight>=root.offsetWidth){item.style.flexWrap='wrap';item.style.width=(root.offsetHeight>root.offsetWidth?760:1000)+'px'}
 // fit the window to the stage at its own shape (zoom re-lays out, so text stays sharp)
 const k=Math.min(SW*.96/item.offsetWidth, SH*.94/item.offsetHeight, 2.2); item.style.zoom=k;
 const P='perspective(2400px) ';
 const T=(ry,rx,x,y,s)=>P+`translate(${x}%,${y}%) rotateY(${ry}deg) rotateX(${rx}deg) scale(${s})`;
 const M={'tilt-left':[T(34,10,16,4,.82),T(11,4,0,0,.97),T(3,1,0,0,1)],
          'tilt-right':[T(-34,10,-16,4,.82),T(-11,4,0,0,.97),T(-3,1,0,0,1)],
          'rise':[T(0,42,0,34,.8),T(0,13,0,0,.97),T(0,3,0,0,1)],
          'push':[T(0,0,0,6,.72),T(0,0,0,0,.95),T(0,0,0,0,1)],
          'swing':[T(30,6,10,0,.86),T(9,4,0,0,.97),T(-8,2,0,0,1)]}[m.motion];
 const en=q('.genter');
 en.animate([{transform:M[0],opacity:0,filter:'blur(16px)',offset:0,easing:EASE},{transform:M[1],opacity:1,filter:'blur(0px)',offset:Math.min(.4,700/d),easing:'linear'},{transform:M[2],opacity:1,filter:'blur(0px)',offset:1}],{delay:st,duration:d+300,fill:'both'});
 // hand over to the next scene
 A(q('.gexit'),[{transform:'none',opacity:1,filter:'blur(0px)'},{transform:'translateX(-14%) scale(.93)',opacity:0,filter:'blur(12px)'}],st+d-60,330,'cubic-bezier(.5,0,.8,.4)');
 all('[data-in]').forEach((el,i)=>A(el,[{opacity:0,transform:'translateY(26px)'},{opacity:1,transform:'none'}],st+240+i*110,520));
 all('[data-type]').forEach((el,i)=>{const n=Math.max(1,el.textContent.length);
   A(el,[{clipPath:'inset(0 100% 0 0)'},{clipPath:'inset(0 0% 0 0)'}],st+300+i*d*.2,Math.min(d*.4,n*38),`steps(${n})`)});
 const f=q('[data-focus]'), click=q('[data-click]'), at=d*.52;
 if(f){
  const card=f.classList.contains('gcard');
  if(m.ui!=='image'&&m.ui!=='phone'){
   const glow='0 26px 50px -18px color-mix(in srgb,var(--ga) 55%,transparent)';
   f.animate([{transform:'translateZ(0) scale(1)',boxShadow:'0 0 0 0 transparent',borderColor:'transparent'},
              {transform:card?'translateZ(120px) scale(1.12)':'scale(1.045)',boxShadow:glow,borderColor:getComputedStyle(root).getPropertyValue('--ga')}],
             {delay:st+at,duration:420,easing:EASE,fill:'both'});
   if(m.ui==='choices') A(f.querySelector('u'),[{background:'transparent',borderColor:'#8A90A8'},{background:'var(--ga)',borderColor:'var(--ga)'}],st+at+60,200);
   if(['choices','thread','post','table','list','gallery'].includes(m.ui))
     [...f.parentElement.children].filter(c=>c!==f&&c.hasAttribute&&c.matches('.gopt,.gtweet,.gpara,.grow,.gcard'))
       .forEach(c=>c.animate([{filter:'opacity(1)'},{filter:'opacity(.62)'}],{delay:st+at,duration:420,fill:'forwards'}));
  } else A(f,[{opacity:0,transform:'scale(1.18)'},{opacity:1,transform:'scale(1)'}],st+at,420);
  // camera: a gentle push toward the focus that never crops it
  if(!card&&m.ui!=='phone'){
   const [fx,fy]=pos(f,item), dx=(fx-item.offsetWidth/2)*k, dy=(fy-item.offsetHeight/2)*k;
   const s=Math.max(1,Math.min(m.motion==='push'?1.16:1.06, root.offsetWidth*.97/(item.offsetWidth*k)));
   A(q('.gcam'),[{transform:'translate(0,0) scale(1)'},{transform:`translate(${-dx*(s-1)}px,${-dy*s*.35}px) scale(${s})`}],st+at-120,d-at+200,'cubic-bezier(.4,0,.2,1)');
  }
 }
 const target=click||f;
 if(m.cursor&&target){
  const [x,y]=pos(target,item);
  const c=document.createElement('div'); c.className='gcur';
  c.innerHTML='<svg viewBox="0 0 24 24" width="46" height="46"><path d="M5 2.5 19 13h-7.2l4 7.4-3.1 1.6-4-7.5L4 19.5z" fill="#fff" stroke="#111322" stroke-width="1.5" stroke-linejoin="round"/></svg>';
  const r=document.createElement('div'); r.className='gring'; item.append(r,c);
  const tx=x+target.offsetWidth*.18, ty=y+4, hit=click?d*.7:at;
  A(c,[{transform:`translate(${item.offsetWidth*.92}px,${item.offsetHeight*1.06}px)`,opacity:0},{opacity:1,offset:.25},{transform:`translate(${tx}px,${ty}px)`,opacity:1}],st+hit-620,600,'cubic-bezier(.35,0,.15,1)');
  r.style.left=tx+'px'; r.style.top=ty+'px';
  r.animate([{opacity:.9,transform:'scale(.2)'},{opacity:0,transform:'scale(1.6)'}],{delay:st+hit,duration:480,fill:'forwards'});
 }
}
})();
"""
