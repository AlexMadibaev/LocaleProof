import {fontReport, localeReport, parseStrict, rankFonts, demoScenario} from "./core.mjs";
const $=id=>document.getElementById(id);
let demoSelected=false;
const make=(tag,cls,text)=>{const el=document.createElement(tag);if(cls)el.className=cls;if(text!==undefined)el.textContent=text;return el};
function selectPanel(panel){document.querySelectorAll(".tab").forEach(t=>{const active=t.dataset.panel===panel;t.classList.toggle("active",active);t.setAttribute("aria-pressed",String(active));$(t.dataset.panel).hidden=!active})}
document.querySelectorAll(".tab").forEach(b=>b.addEventListener("click",()=>selectPanel(b.dataset.panel)));
$("font-file").addEventListener("change",()=>{demoSelected=false;$("font-filename").textContent=$("font-file").files[0]?.name||"Choose a font file"});
for(const [file,text] of [["reference-file","reference"],["translation-file","translation"]]){$(file).addEventListener("change",async()=>{const f=$(file).files[0];if(f){if(f.size>2*1024*1024){error($("locale-result"),"File exceeds 2 MiB");return;}$(text).value=await f.text()}})}
const head=(box,title,status,cls)=>{box.replaceChildren();const h=make("div","result-head");h.append(make("p","eyebrow",title),make("span","badge "+cls,status));box.append(h)}
const error=(box,message)=>{head(box,"REPORT","ERROR","bad");box.append(make("h3","errors","Unable to complete check"),make("p","",message))}
const api=async(path,data)=>{if(path==="/api/locale")return localeReport(parseStrict(data.reference),parseStrict(data.translation));const bytes=Uint8Array.from(atob(data.data),c=>c.charCodeAt(0));return fontReport(bytes.buffer,data.filename,data.locales,data.sample)};
function download(box,report){const b=make("button","secondary","Download JSON report");b.addEventListener("click",()=>{const url=URL.createObjectURL(new Blob([JSON.stringify(report,null,2)],{type:"application/json"}));const a=make("a");a.href=url;a.download="localeproof-"+report.kind+".json";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)});const row=make("div","actions");row.append(b);box.append(row)}
function fontResult(r){const box=$("font-result");head(box,"COVERAGE REPORT",r.pass?"PASS":"MISSING GLYPHS",r.pass?"good":"bad");box.append(make("div","metric",r.coverage+"%"),make("p","muted",r.family+" · "+r.present+" of "+r.required+" characters"));const bar=make("div","progress"),fill=make("div","progress-fill");fill.style.width=r.coverage+"%";bar.append(fill);box.append(bar);for(const l of r.locales){const row=make("div","row");row.append(make("strong","",l.name),make("small","",l.present+" / "+l.required+" supported"));box.append(row)}if(r.missing.length){box.append(make("h3","",r.missing.length+" missing glyphs"));const grid=make("div","glyphs");for(const v of r.missing.slice(0,200)){const chip=make("span","glyph",v.char);chip.title=v.codepoint+" — "+v.name;grid.append(chip)}box.append(grid);if(r.missing.length>200)box.append(make("p","small","Complete list in downloaded report."))}box.append(make("p","small",r.limitations));download(box,r)}
async function analyzeFont(){
const b=$("font-run");b.disabled=true;
try{
 const f=$("font-file").files[0];
 if(!f&&!demoSelected)throw new Error("Choose a font file first.");
 if(f&&f.size>20*1024*1024)throw new Error("File must be smaller than 20 MiB.");
 const locales=[...document.querySelectorAll("#fonts .chips input:checked")].map(x=>x.value);
 const sample=$("sample").value;
 let buffer,filename;
 if(demoSelected){const r=await fetch("/demo.ttf");if(!r.ok)throw new Error("Sample font unavailable");buffer=await r.arrayBuffer();filename="Synthetic demo";}
 else{buffer=await f.arrayBuffer();filename=f.name;}
 fontResult(await fontReport(buffer,filename,locales,sample));
}catch(e){error($("font-result"),e.message||"Cannot read file")}finally{b.disabled=false}}
$("font-run").addEventListener("click",analyzeFont);

function localeResult(r){const box=$("locale-result");head(box,"TRANSLATION REPORT",r.pass?(r.warnings?"REVIEW":"PASS"):"ISSUES FOUND",r.pass?"good":"bad");box.append(make("div","metric",String(r.errors)),make("p","muted",r.errors+(r.errors===1?" error":" errors")+" · "+r.warnings+(r.warnings===1?" warning":" warnings")+" · "+r.compared+" matched values"));for(const [type,count] of Object.entries(r.counts)){const row=make("div","row");row.append(make("strong","",type.replaceAll("_"," ")),make("small","",String(count)));box.append(row)}for(const i of r.issues.slice(0,100)){const row=make("div","row issue");row.append(make("code","",i.path||"/"),make("small","",i.type.replaceAll("_"," ")));box.append(row)}box.append(make("p","small",r.limitations));download(box,r)}
async function compare(){const b=$("locale-run");b.disabled=true;try{localeResult(await api("/api/locale",{reference:$("reference").value,translation:$("translation").value}))}catch(e){error($("locale-result"),e.message)}finally{b.disabled=false}}
$("locale-run").addEventListener("click",compare);
$("locale-demo").addEventListener("click",()=>{$("reference").value=JSON.stringify({navigation:{home:"Home",about:"About",contact:"Contact us"},welcome:"Hello, {name}!",cta:"Get started"},null,2);$("translation").value=JSON.stringify({navigation:{home:"Асосӣ",about:"Дар бораи мо"},welcome:"Салом, {{name}}!",cta:"Get started"},null,2);compare()});

$("font-demo").addEventListener("click",()=>{demoSelected=true;$("font-file").value="";$("font-filename").textContent="Synthetic demo (Latin only)";document.querySelectorAll("#fonts .chips input").forEach(x=>x.checked=["en","tg"].includes(x.value));$("sample").value="Ғғ Ӣӣ Ққ Ӯӯ Ҳҳ Ҷҷ";analyzeFont()});

let rankDemo=null;
$("rank-files").addEventListener("change",()=>{rankDemo=null;$("rank-filename").textContent=$("rank-files").files.length+" candidate fonts"});
function showRank(report){const box=$("rank-result");head(box,"RANKING REPORT",report.pass?"MATCH FOUND":"NO FULL MATCH",report.pass?"good":"bad");box.append(make("div","metric",String(report.full_matches)),make("p","muted",report.full_matches+" full matches of "+report.fonts.length+" candidates"));for(const r of report.fonts){const card=make("div","rank-card");if(r.error){card.append(make("strong","",r.filename),make("small","errors",r.error));}else{const top=make("div","row");top.append(make("strong","",r.filename),make("span","",r.coverage+"%"));const bar=make("div","rank-bar"),fill=make("span");fill.style.width=r.coverage+"%";bar.append(fill);card.append(top,bar,make("small","",r.present+" of "+r.required+" characters"+(r.pass?" · full match":" · "+r.missing.length+" missing")));if(r.missing.length){const g=make("div","glyphs rank-glyphs");for(const c of r.missing.slice(0,18)){const chip=make("span","glyph",c.char);chip.title=c.codepoint;g.append(chip)}card.append(g)}}box.append(card)}box.append(make("p","small",report.limitations));download(box,report);}
async function runRank(){const button=$("rank-run");button.disabled=true;try{
 const locales=[...document.querySelectorAll("#rank-languages input:checked")].map(x=>x.value),sample=$("rank-sample").value;
 let inputs=[];if(rankDemo){const samples=rankDemo==="tajik"?[["Unbounded · original","/fonts/unbounded.ttf"],["Fira Sans · original","/fonts/fira-sans-regular.ttf"]]:[["Latin only (synthetic)","/demo.ttf"],["Latin + Tajik (synthetic)","/demo-multilingual.ttf"]];for(const [name,url] of samples){const res=await fetch(url);if(!res.ok)throw new Error("Could not load sample");inputs.push({filename:name,buffer:await res.arrayBuffer()})}}
 else{const files=[...$("rank-files").files];if(!files.length||files.length>20)throw new Error("Choose 1–20 fonts");if(files.some(f=>f.size>20*1024*1024)||files.reduce((sum,f)=>sum+f.size,0)>80*1024*1024)throw new Error("Limit: 20 MiB per font, 80 MiB total");for(const f of files)inputs.push({filename:f.name,buffer:await f.arrayBuffer()})}
 showRank(await rankFonts(inputs,locales,sample));
 if(rankDemo==="tajik"){const b=$("rank-result"),provenance=make("p","small","Original Google Fonts files, SIL OFL 1.1. Results apply to these exact binaries. ");const link=make("a","source-link","Sources and licenses");link.href="/fonts/SOURCES.md";provenance.append(link);b.append(provenance);shareDemo(b,"tajik")}else if(rankDemo==="synthetic")shareDemo($("rank-result"),"synthetic");
}catch(e){error($("rank-result"),e.message)}finally{button.disabled=false}}
$("rank-run").addEventListener("click",runRank);
$("rank-demo").addEventListener("click",()=>{rankDemo="synthetic";$("rank-files").value="";$("rank-filename").textContent="2 synthetic candidate fonts";document.querySelectorAll("#rank-languages input").forEach(x=>x.checked=["en","tg"].includes(x.value));$("rank-sample").value="Ғғ Ӣӣ Ққ Ӯӯ Ҳҳ Ҷҷ";runRank()});

function shareDemo(box,id){
 const row=make("div","share-demo");
 const label=make("label","small","Preset link (no uploaded data)");
 const input=make("input","share-url");input.type="url";input.readOnly=true;input.setAttribute("aria-label","Public demo link");
 const url=new URL(location.pathname,location.origin);url.searchParams.set("demo",id);input.value=url.toString();
 const copy=make("button","secondary","Copy link");copy.addEventListener("click",async()=>{try{await navigator.clipboard.writeText(input.value);copy.textContent="Copied"}catch{input.focus();input.select();copy.textContent="Select and copy"}});
 row.append(label,input,copy);box.append(row);
}
async function realTajikDemo(reveal=false){rankDemo="tajik";$("rank-files").value="";$("rank-filename").textContent="Unbounded + Fira Sans (original OFL fonts)";document.querySelectorAll("#rank-languages input").forEach(x=>x.checked=x.value==="tg");$("rank-sample").value="Ғғ Ӣӣ Ққ Ӯӯ Ҳҳ Ҷҷ";selectPanel("rank");await runRank();if(reveal)revealReport("rank")}
$("rank-real").addEventListener("click",()=>realTajikDemo(false));
async function translationCase(fixed=false){
 selectPanel("locales");
 $("reference").value=JSON.stringify({welcome:"Hello, {name}!"},null,2);
 $("translation").value=JSON.stringify({welcome:fixed?"Салом, {name}!":"Салом, {{name}}!"},null,2);
 await compare();shareDemo($("locale-result"),fixed?"translations-fixed":"translations");revealReport("locales");
}
function revealReport(panel){const target=matchMedia("(max-width: 800px)").matches?$(panel==="locales"?"locale-result":panel+"-result"):$(panel);target?.scrollIntoView({block:"start",behavior:"instant"})}
const scenario=demoScenario(location.search);
if(scenario==="tajik")realTajikDemo(true);
else if(scenario==="translations"||scenario==="translations-fixed")translationCase(scenario==="translations-fixed");
else if(scenario==="font"){selectPanel("fonts");$("font-demo").click()}
else if(scenario==="synthetic"){selectPanel("rank");$("rank-demo").click()}
