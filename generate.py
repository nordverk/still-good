#!/usr/bin/env python3
"""Generate Fortfarande bra? / 还能用吗？ / Still Good? SEO static site.

Source of truth: data.json (extracted from the app database, 426 products).
Re-run after data changes:  python3 generate.py
Output: site/  (push its contents to the GitHub Pages repository root)
"""
import html, json, os, shutil

BASE = "https://nordverk.github.io/still-good"
ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "site")
DATA = json.load(open(os.path.join(ROOT, "data.json"), encoding="utf-8"))
CATS = {c["id"]: c for c in DATA["categories"]}
FOODS = DATA["foods"]
LANGS = ["sv", "zh", "en"]
BRAND = {"sv": "Fortfarande bra?", "zh": "还能用吗？", "en": "Still Good?"}
NONFOOD = {"kosttillskott", "personvard", "barn-husdjur"}

L = {
 "sv": dict(home="Hem", search="Sök i verktyget", cat="Kategori",
   answer="Kort svar", signs="Så ser du om det blivit dåligt", look="Se", smell="Lukta", taste="Smaka",
   storage="Förvaring", freeze="Kan det frysas?", useup="Använd upp det",
   related="Relaterade produkter", confidence="Tillförlitlighet: högre – uppgifterna kommer från vår databas med försiktiga riktlinjer. Det är allmän information, inte en garanti för just din förpackning.",
   disclaimer="Ansvarsfriskrivning: Detta är allmän information och ersätter inte livsmedels- eller medicinsk rådgivning. Produkter med sista förbrukningsdag, rått kött och rå fisk ska slängas när datumet passerat. Är du osäker – släng. Du ansvarar själv för din bedömning.",
   app="Vill du kontrollera ett exakt datum, skanna en streckkod eller fotografera produkten? Använd vårt gratis verktyg",
   bast="bäst före är ett kvalitetsdatum: produkten är ofta bra en tid efteråt om den förvarats rätt och luktar, ser ut och smakar normalt.",
   sista="sista förbrukningsdag är ett säkerhetsdatum: efter det datumet ska produkten inte användas.",
   none="Produkten har oftast inget datum på förpackningen – bedöm efter utseende, lukt och hur den förvarats.",
   days=lambda d: f"Vår försiktiga riktlinje: ofta användbar upp till cirka {d} dagar efter datumet, oöppnad och rätt förvarad.",
   days0="Vår riktlinje: använd inte efter datumet – släng.",
   opened=lambda d: f"Öppnad förpackning: använd helst inom cirka {d} dagar.",
   faq_days="Hur länge håller det efter datumet?", faq_signs="Hur märker jag att det blivit dåligt?",
   faq_freeze="Kan jag frysa det?",
   title=lambda n, c: f"{n} efter bäst före – går det att {'använda' if c in NONFOOD else 'dricka' if c=='dryck' else 'äta'}?",
   desc=lambda n: f"Har {n.lower()} passerat bäst före? Se hur länge det ofta håller, tecken på att det blivit dåligt, förvaring och frysning – försiktiga riktlinjer på svenska.",
   intro=lambda n: f"Har du {n.lower()} hemma som passerat datumet? Här är vad som gäller, hur du kontrollerar det och när du ska slänga."),
 "zh": dict(home="首页", search="打开查询工具", cat="类别",
   answer="简短回答", signs="怎么判断变质", look="看", smell="闻", taste="尝",
   storage="储存", freeze="能冷冻吗？", useup="尽快用掉",
   related="相关产品", confidence="可信度：较高——信息来自我们的数据库和保守原则。这是一般信息，不保证适用于你的这一件产品。",
   disclaimer="免责声明：本页为一般信息，不构成食品安全或医疗建议。标有 sista förbrukningsdag（最后食用日期）的产品、生肉和生鱼过期后应丢弃。不确定时丢弃最安全，使用者自行承担判断责任。",
   app="想按确切日期判断、扫条码或拍照识别？使用我们的免费工具",
   bast="bäst före 是品质日期：储存得当、看闻尝都正常时，过期后一段时间通常仍可使用。",
   sista="sista förbrukningsdag 是安全日期：过了这个日期不应再使用。",
   none="这类产品通常没有日期标注——根据外观、气味和储存情况判断。",
   days=lambda d: f"我们的保守原则：未开封且储存得当，通常可在日期后约 {d} 天内使用。",
   days0="我们的原则：过期后不要使用——丢弃。",
   opened=lambda d: f"开封后：建议约 {d} 天内用完。",
   faq_days="过期后还能放多久？", faq_signs="怎么判断已经变质？", faq_freeze="可以冷冻吗？",
   title=lambda n, c: f"{n}过期还能{'用' if c in NONFOOD else '吃'}吗？",
   desc=lambda n: f"{n}过了最佳食用日期还能用吗？查看保守期限、变质迹象、储存和冷冻建议。",
   intro=lambda n: f"家里有过期的{n}？这里说明原则、检查方法和什么时候必须丢弃。"),
 "en": dict(home="Home", search="Open the checker tool", cat="Category",
   answer="Short answer", signs="How to tell if it has gone bad", look="Look", smell="Smell", taste="Taste",
   storage="Storage", freeze="Can you freeze it?", useup="Use it up",
   related="Related products", confidence="Confidence: higher – this comes from our database of cautious guidelines. It is general information, not a guarantee for your specific pack.",
   disclaimer="Disclaimer: This is general information, not food-safety or medical advice. Products past their use-by date (sista förbrukningsdag), raw meat and raw fish should be thrown away. If in doubt, throw it out. You are responsible for your own judgement.",
   app="Want to check an exact date, scan a barcode or photograph the product? Use our free tool",
   bast="Best before is a quality date: the product is often fine for a while afterwards if stored correctly and it looks, smells and tastes normal.",
   sista="Use-by (sista förbrukningsdag) is a safety date: do not use the product after that date.",
   none="This product usually has no date marking – judge by appearance, smell and how it was stored.",
   days=lambda d: f"Our cautious guideline: often usable up to about {d} days past the date, unopened and stored correctly.",
   days0="Our guideline: do not use after the date – throw it away.",
   opened=lambda d: f"Once opened: use within about {d} days.",
   faq_days="How long does it keep past the date?", faq_signs="How can I tell it has gone bad?",
   faq_freeze="Can I freeze it?",
   title=lambda n, c: f"{n} past best before – still good?",
   desc=lambda n: f"Has your {n.lower()} passed its best-before date? See how long it often keeps, signs it has gone bad, storage and freezing advice.",
   intro=lambda n: f"Got {n.lower()} at home past its date? Here is the guideline, how to check it, and when to throw it away."),
}

CSS = """body{font-family:system-ui,-apple-system,'Segoe UI',Roboto,'PingFang SC','Microsoft YaHei',sans-serif;margin:0;background:#f7faf5;color:#1a2b1e;line-height:1.6}
main{max-width:44rem;margin:0 auto;padding:1rem 1.1rem 3rem}header{padding:1rem 1.1rem;max-width:44rem;margin:0 auto}
a{color:#166534}h1{font-size:1.7rem;line-height:1.25;color:#14532d}h2{font-size:1.15rem;margin-top:1.6rem;color:#14532d}
.card{background:#fff;border:1px solid #dce8dc;border-radius:1rem;padding:1rem 1.1rem;margin:1rem 0}
.small{font-size:.88rem;color:#5f7263}.brand{font-weight:800;color:#14532d;text-decoration:none;font-size:1.15rem}
.langs a{margin-right:.8rem}ul{padding-left:1.2rem}footer{max-width:44rem;margin:0 auto;padding:1rem 1.1rem 2.5rem}
@media(prefers-color-scheme:dark){body{background:#0c140e;color:#f0f0f0}.card{background:#16211a;border-color:#26382b}h1,h2,.brand{color:#86efac}a{color:#4ade80}.small{color:#9ca3af}}"""

GC = "<script>(function(){try{if(location.hash==='#nordverk-self'){var on=localStorage.getItem('nordverk-self')==='t';localStorage.setItem('nordverk-self',on?'':'t');alert(on?'Self stats OFF / 自己的访问不再单独统计':'Self stats ON / 自己的访问将单独统计');history.replaceState(null,'',location.pathname+location.search)}}catch(e){}var self=false;try{self=localStorage.getItem('nordverk-self')==='t'}catch(e){}window.NORDVERK_SELF=self;if(self){window.goatcounter={path:function(p){p=p||location.pathname;if(p.indexOf('/still-good/')===0||p==='/still-good')return p;return '/still-good'+(p.charAt(0)==='/'?p:'/'+p)}};}var s=document.createElement('script');s.async=true;s.src='//gc.zgo.at/count.js';s.setAttribute('data-goatcounter',self?'https://nordverk-self.goatcounter.com/count':'https://fortfarande-bra.goatcounter.com/count');document.body.appendChild(s)})()</script>"

NV = "<script>window.NV_SITE='still-good';" + r'''(function(){try{
if(localStorage.getItem('nordverk-self')==='t')return;
var SITE=window.NV_SITE||'unknown',start=Date.now(),visible=0,lastShow=document.hidden?0:Date.now(),interacted=false,sent=false;
var events={},errors={},miss=[];
function retention(){try{var today=new Date().toISOString().slice(0,10),first=localStorage.getItem('nv-first:'+SITE);
 if(!first){localStorage.setItem('nv-first:'+SITE,today);return 'new'}
 var age=Math.round((Date.parse(today)-Date.parse(first))/864e5);
 return age===1?'d1':age===7?'d7':age===0?'new':'returning'}catch(e){return 'returning'}}
var ret=retention();
window.nvStats={
 event:function(k,n){k=String(k).slice(0,80);events[k]=(events[k]||0)+(n||1);interacted=true},
 error:function(k,n){k=String(k).slice(0,80);errors[k]=(errors[k]||0)+(n||1)},
 searchMiss:function(t){if(t&&miss.length<10)miss.push(String(t).slice(0,40))},
 complete:function(k){this.event('complete:'+k)},startTask:function(k){this.event('start:'+k)}
};
document.addEventListener('click',function(e){
 var el=e.target.closest&&e.target.closest('button,a,[role=button]');if(!el)return;interacted=true;
 var label=(el.getAttribute('aria-label')||el.textContent||'').replace(/\s+/g,' ').replace(/\d+/g,'#').trim().slice(0,60);
 if(/分享|share|dela|مشاركة|اشتراک|wadaag/i.test(label))window.nvStats.event('share-click');
 else if(label)window.nvStats.event('click:'+label);
},true);
document.addEventListener('visibilitychange',function(){
 if(document.hidden){if(lastShow)visible+=Date.now()-lastShow;lastShow=0}
 else lastShow=Date.now()});
function flush(){if(sent)return;sent=true;
 if(lastShow)visible+=Date.now()-lastShow;
 var body=JSON.stringify({site:SITE,path:location.pathname,dwell:Math.round(visible/1000),interacted:interacted,events:events,errors:errors,searchMiss:miss,retention:ret,device:(Math.min(screen.width,screen.height)<600?'mobile':Math.min(screen.width,screen.height)<1024&&'ontouchstart'in window?'tablet':'desktop'),lang:(navigator.language||'').toLowerCase()});
 try{if(navigator.sendBeacon&&navigator.sendBeacon('https://nordverk-stats.nordverk-app.workers.dev/collect',new Blob([body],{type:'application/json'})))return}catch(e){}
 try{fetch('https://nordverk-stats.nordverk-app.workers.dev/collect',{method:'POST',body:body,keepalive:true,headers:{'Content-Type':'application/json'}})}catch(e){}}
window.addEventListener('pagehide',flush);
}catch(e){}})();''' + "</script>"

def esc(s): return html.escape(str(s), quote=True)
def cap(lang): return lang.capitalize()  # Sv/Zh/En suffixes in data

def page(lang, title, desc, body, path, faq=None):
    alts = "".join(f'<link rel="alternate" hreflang="{l}" href="{BASE}/{l}/{path}">' for l in LANGS)
    xd = BASE + "/" if path == "index.html" else f"{BASE}/sv/{path}"
    alts += f'<link rel="alternate" hreflang="x-default" href="{xd}">'
    og = (f'<meta property="og:type" content="website"><meta property="og:site_name" content="{esc(BRAND[lang])}">'
          f'<meta property="og:title" content="{esc(title)} | {esc(BRAND[lang])}">'
          f'<meta property="og:description" content="{esc(desc)}">'
          f'<meta property="og:url" content="{BASE}/{lang}/{path}">'
          f'<meta property="og:locale" content="{"sv_SE" if lang=="sv" else "zh_CN" if lang=="zh" else "en_GB"}">'
          '<meta name="twitter:card" content="summary">')
    faq_ld = ""
    if faq:
        faq_ld = '<script type="application/ld+json">' + json.dumps(
            {"@context": "https://schema.org", "@type": "FAQPage",
             "mainEntity": [{"@type": "Question", "name": q,
                             "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]},
            ensure_ascii=False) + "</script>"
    nav = " ".join(f'<a href="../{l}/{path}">{BRAND[l]}</a>' for l in LANGS if l != lang)
    return f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} | {esc(BRAND[lang])}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{BASE}/{lang}/{path}">{alts}{og}
<link rel="stylesheet" href="../style.css">{faq_ld}</head><body>
<header><a class="brand" href="../{lang}/index.html">{esc(BRAND[lang])}</a>
<span class="langs"> {nav}</span></header>
<main>{body}</main>
<footer class="small">{esc(L[lang]['disclaimer'])}<br>© Nordverk</footer>
{GC}{NV}</body></html>"""

DUP = {l: {n for n in (x[l] for x in FOODS) if sum(1 for y in FOODS if y[l] == n) > 1} for l in LANGS}

def product_page(item, lang):
    t, c = L[lang], CATS[item["cat"]]
    s = cap(lang)
    name = item[lang]
    if name in DUP[lang]:
        same_cat = sum(1 for y in FOODS if y[lang] == name and y["cat"] == item["cat"]) > 1
        tag = item["sv"] if same_cat else c[lang]
        name = f"{name}（{tag}）" if lang == "zh" else f"{name} ({tag.lower()})" 
    title = t["title"](name, item["cat"])
    marking = t[item["marking"]] if item["marking"] in ("bast", "sista") else t["none"]
    days_txt = t["days0"] if item["days"] == 0 else t["days"](item["days"])
    opened = f"<p>{esc(t['opened'](item['openedDays']))}</p>" if item.get("openedDays") else ""
    note = f"<p>{esc(item['note'+s])}</p>" if item.get("note" + s) else ""
    look = item.get("signsLook" + s) or c["signs"]["look" + s]
    smell = item.get("signsSmell" + s) or c["signs"]["smell" + s]
    taste = item.get("signsTaste" + s) or c["signs"]["taste" + s]
    storage = item.get("storage" + s) or c["storage" + s]
    freeze = item.get("freeze" + s)
    useup = item.get("useUp" + s) or c.get("useUp" + s)
    related = [x for x in FOODS if x["cat"] == item["cat"] and x["id"] != item["id"]][:6]
    rel = "".join(f'<li><a href="{x["id"]}.html">{esc(t["title"](x[lang], x["cat"]))}</a></li>' for x in related)
    body = f"""<h1>{esc(title)}</h1><p>{esc(t['intro'](name))}</p>
<p class="small">{esc(t['cat'])}: {esc(c[lang])}</p>
<div class="card"><h2>{esc(t['answer'])}</h2><p>{esc(marking)}</p><p><strong>{esc(days_txt)}</strong></p>{opened}{note}</div>
<h2>{esc(t['signs'])}</h2><ul><li><strong>{esc(t['look'])}:</strong> {esc(look)}</li>
<li><strong>{esc(t['smell'])}:</strong> {esc(smell)}</li><li><strong>{esc(t['taste'])}:</strong> {esc(taste)}</li></ul>
<h2>{esc(t['storage'])}</h2><p>{esc(storage)}</p>"""
    if freeze:
        body += f"<h2>{esc(t['freeze'])}</h2><p>{esc(freeze)}</p>"
    if useup:
        body += f"<h2>{esc(t['useup'])}</h2><ul>" + "".join(f"<li>{esc(u)}</li>" for u in useup) + "</ul>"
    body += f"""<div class="card"><p>{esc(t['app'])}: <a href="../app.html">{esc(BRAND[lang])}</a></p>
<p class="small">{esc(t['confidence'])}</p></div>
<h2>{esc(t['related'])}</h2><ul>{rel}</ul>"""
    faq = [(title, f"{marking} {days_txt}"),
           (t["faq_signs"], f"{look} {smell}")]
    if freeze:
        faq.append((t["faq_freeze"], freeze))
    return page(lang, title, t["desc"](name), body, item["id"] + ".html", faq)

def home_page(lang):
    t = L[lang]
    secs = ""
    for c in DATA["categories"]:
        items = [x for x in FOODS if x["cat"] == c["id"]]
        links = "".join(f'<li><a href="{x["id"]}.html">{esc(t["title"](x[lang], x["cat"]))}</a></li>' for x in items)
        secs += f"<h2>{esc(c[lang])}</h2><ul>{links}</ul>"
    intro = {"sv": "Har maten, kosttillskottet eller hudvårdsprodukten passerat datumet? Här får du försiktiga riktlinjer för 426 produkter – hur länge de ofta håller, tecken på att de blivit dåliga, förvaring och frysning.",
             "zh": "食品、保健品或护肤品过期了？这里有 426 种产品的保守原则：通常还能放多久、变质迹象、储存和冷冻建议。",
             "en": "Has your food, supplement or skincare passed its date? Cautious guidelines for 426 products – how long they often keep, signs they have gone bad, storage and freezing."}[lang]
    body = f"""<h1>{esc(BRAND[lang])}</h1><p>{esc(intro)}</p>
<div class="card"><p>{esc(t['app'])}: <a href="../app.html">{esc(BRAND[lang])}</a></p></div>{secs}"""
    hometitle = {"sv": "Mat efter bäst före – går det att äta?", "zh": "食品过期还能吃吗？", "en": "Food past best before – still good?"}[lang]
    return page(lang, hometitle, intro, body, "index.html")

PRESERVE = ["app.html", "data.json", "README.md", "generate.py"]

def main():
    saved = {}
    for f in PRESERVE:
        p = os.path.join(OUT, f)
        if os.path.exists(p):
            saved[f] = open(p, "rb").read()
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    for f, content in saved.items():
        open(os.path.join(OUT, f), "wb").write(content)
    open(os.path.join(OUT, "style.css"), "w", encoding="utf-8").write(CSS)
    urls = [BASE + "/"]
    for lang in LANGS:
        d = os.path.join(OUT, lang)
        os.makedirs(d)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(home_page(lang))
        urls.append(f"{BASE}/{lang}/index.html")
        for item in FOODS:
            open(os.path.join(d, item["id"] + ".html"), "w", encoding="utf-8").write(product_page(item, lang))
            urls.append(f"{BASE}/{lang}/{item['id']}.html")
    # root index: language picker
    root = f"""<!doctype html><html lang="sv"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Fortfarande bra? 还能用吗？ Still Good?</title>
<meta name="description" content="Expired food, supplements and skincare – still good? Cautious guidelines for 426 products in Swedish, Chinese and English.">
<link rel="canonical" href="{BASE}/"><link rel="alternate" hreflang="sv" href="{BASE}/sv/index.html"><link rel="alternate" hreflang="zh" href="{BASE}/zh/index.html"><link rel="alternate" hreflang="en" href="{BASE}/en/index.html"><link rel="alternate" hreflang="x-default" href="{BASE}/">
<meta property="og:type" content="website"><meta property="og:title" content="Fortfarande bra? 还能用吗？ Still Good?"><meta property="og:description" content="Expired food, supplements and skincare – still good? Cautious guidelines for 426 products in Swedish, Chinese and English."><meta property="og:url" content="{BASE}/"><meta name="twitter:card" content="summary">
<link rel="stylesheet" href="style.css"></head><body><main>
<h1>Fortfarande bra? 还能用吗？ Still Good?</h1>
<p>Har maten, kosttillskottet eller hudvårdsprodukten passerat bäst före eller sista förbrukningsdag? Här får du försiktiga riktlinjer för 426 produkter: hur länge de ofta håller efter datumet, tecken på att de blivit dåliga, förvaring och frysning.</p>
<p>食品、保健品或护肤品过了最佳食用日期（bäst före）或最后食用日期（sista förbrukningsdag）？这里有 426 种产品的保守原则：过期后通常还能放多久、变质迹象、储存和冷冻建议。</p>
<p>Has your food, supplement or skincare passed its best-before or use-by date? Cautious guidelines for 426 products: how long they often keep past the date, signs they have gone bad, storage and freezing.</p>
<ul><li><a href="sv/index.html">Svenska – Fortfarande bra?</a></li>
<li><a href="zh/index.html">中文 – 还能用吗？</a></li>
<li><a href="en/index.html">English – Still Good?</a></li>
<li><a href="app.html">Öppna verktyget / 打开查询工具 / Open the checker tool</a></li></ul>
</main><footer class="small">© Nordverk</footer>{GC}{NV}</body></html>"""
    open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(root)
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    import datetime
    today = datetime.date.today().isoformat()
    sm += [f"<url><loc>{u}</loc><lastmod>{today}</lastmod></url>" for u in urls]
    sm.append(f"<url><loc>{BASE}/app.html</loc><lastmod>{today}</lastmod></url>")
    sm.append("</urlset>")
    open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(sm))
    open(os.path.join(OUT, "robots.txt"), "w", encoding="utf-8").write(
        f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    open(os.path.join(OUT, ".nojekyll"), "w").write("")
    llms = ["# Still Good? / Fortfarande bra? / 还能用吗？", "",
      "> Cautious guidelines for 426 foods, supplements and skincare products past their best-before (bäst före) or use-by (sista förbrukningsdag) date: how long they often keep, signs of spoilage, storage and freezing. In Swedish, Chinese and English. General information only, not a guarantee for a specific pack; if in doubt, throw it out.", "",
      "## Product guides", "",
      f"- [Swedish index]({BASE}/sv/index.html): all 426 products, grouped by category",
      f"- [Chinese index]({BASE}/zh/index.html): 全部 426 种产品，按类别分组",
      f"- [English index]({BASE}/en/index.html): all 426 products, grouped by category",
      f"- [Checker tool]({BASE}/app.html): check an exact date, scan a barcode or photograph a product",
      f"- [Sitemap]({BASE}/sitemap.xml): every product page in all three languages", ""]
    open(os.path.join(OUT, "llms.txt"), "w", encoding="utf-8").write("\n".join(llms))
    n = sum(len(files) for _, _, files in os.walk(OUT))
    size = sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(OUT) for f in fs)
    print(f"generated {n} files, {size/1e6:.2f} MB, {len(urls)} urls")

if __name__ == "__main__":
    main()
