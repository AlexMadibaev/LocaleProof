const LATIN="ABCDEFGHIJKLMNOPQRSTUVWXYZ",RU="АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ";
export const alphabets={en:LATIN,ru:RU,tg:"АБВГҒДЕЁЖЗИӢЙКҚЛМНОПРСТУӮФХҲЧҶШЪЭЮЯ",kk:RU+"ӘҒҚҢӨҰҮҺІ",uz:LATIN+"ʻʼ","uz-2027":"ABDEFGĞHIJKLMNOÖPQRSŞÇTUVXYZʼ"};
const names={en:"English",ru:"Russian",tg:"Tajik",kk:"Kazakh (Cyrillic)",uz:"Uzbek (Latin)","uz-2027":"Uzbek (2027 alphabet preview)"};
const MAX=20*1024*1024;
export function chars(locales,sample=""){const set=new Set;for(const lang of locales){if(!Object.hasOwn(alphabets,lang))throw Error("Unknown language");for(const c of alphabets[lang]+alphabets[lang].toLowerCase())set.add(c)}for(const c of sample.normalize("NFC"))if(!/\s|\p{C}/u.test(c))set.add(c);return set}
function tag(d,offset){return String.fromCharCode(d.getUint8(offset),d.getUint8(offset+1),d.getUint8(offset+2),d.getUint8(offset+3))}
function slice(d,offset,length){if(offset<0||length<0||offset+length>d.byteLength)throw Error("Invalid font table");return new Uint8Array(d.buffer,d.byteOffset+offset,length)}
async function inflate(bytes,limit){const stream=new Blob([bytes]).stream().pipeThrough(new DecompressionStream("deflate"));const reader=stream.getReader();const out=new Uint8Array(limit);let n=0;try{for(;;){const {done,value}=await reader.read();if(done)break;if(n+value.length>limit)throw Error("Invalid WOFF decompressed size");out.set(value,n);n+=value.length}}finally{await reader.cancel().catch(()=>{})}if(n!==limit)throw Error("Invalid WOFF size");return out}
async function table(buf,wanted){
 if(buf.byteLength<12||buf.byteLength>MAX)throw Error("Choose a valid font up to 20 MiB");
 const d=new DataView(buf),type=tag(d,0);
 if(type==="wOF2")throw Error("WOFF2 is supported by the Python CLI; the browser preview currently reads TTF, OTF and WOFF.");
 if(type==="ttcf")throw Error("Font collections (TTC) are not supported in the browser preview.");
 const woff=type==="wOFF";
 if(!woff&&type!=="OTTO"&&type!=="true"&&d.getUint32(0)!==0x00010000)throw Error("Invalid OpenType font");
 const count=d.getUint16(woff?12:4);const dir=woff?44:12,record=woff?20:16;
 if(count<1||count>4096||dir+count*record>d.byteLength)throw Error("Invalid font directory");
 for(let i=0;i<count;i++){
  const at=dir+i*record;if(tag(d,at)!==wanted)continue;
  const offset=d.getUint32(at+(woff?4:8)),len=d.getUint32(at+(woff?8:12));
  if(woff){const orig=d.getUint32(at+12);if(orig>MAX||len>orig)throw Error("Invalid WOFF table size");const bytes=slice(d,offset,len);return len===orig?bytes:await inflate(bytes,orig)}
  return slice(d,offset,len);
 }
 throw Error("Font has no "+wanted+" table");
}
function cmapReader(bytes){
 const d=new DataView(bytes.buffer,bytes.byteOffset,bytes.byteLength);
 if(d.byteLength<4||d.getUint16(0)!==0)throw Error("Invalid cmap header");
 const n=d.getUint16(2);if(4+n*8>d.byteLength)throw Error("Truncated cmap directory");
 const priority=[[3,10],[0,6],[0,4],[3,1],[0,3],[0,2],[0,1],[0,0]];
 let best;
 for(let i=0;i<n;i++){
  const a=4+i*8,platform=d.getUint16(a),encoding=d.getUint16(a+2),offset=d.getUint32(a+4);
  const rank=priority.findIndex(([p,e])=>platform===p&&encoding===e);
  if(rank===-1||offset+2>d.byteLength)continue;
  const fmt=d.getUint16(offset);if(![0,4,6,12,13].includes(fmt))continue;
  if(!best||rank<best.rank)best={rank,offset,fmt};
 }
 if(!best)throw Error("No supported Unicode cmap (formats 0, 4, 6, 12, 13)");
 const {offset:o,fmt}=best;
 const len=fmt>=12?d.getUint32(o+4):d.getUint16(o+2);
 if(len<6||o+len>d.byteLength)throw Error("Invalid cmap subtable size");
 const v=new DataView(d.buffer,d.byteOffset+o,len);
 if(fmt===0){if(len<262)throw Error("Truncated cmap format 0");return cp=>cp<256&&v.getUint8(6+cp)!==0}
 if(fmt===6){const first=v.getUint16(6),count=v.getUint16(8);if(10+count*2>len)throw Error("Truncated cmap format 6");return cp=>cp>=first&&cp<first+count&&v.getUint16(10+2*(cp-first))!==0}
 if(fmt===4){
  const n=v.getUint16(6)/2,end=14,start=end+2*n+2,delta=start+2*n,range=delta+2*n;
  if(!Number.isInteger(n)||n<1||range+2*n>len)throw Error("Invalid cmap format 4");
  return cp=>{if(cp>65535)return false;let lo=0,hi=n-1;while(lo<=hi){const mid=(lo+hi)>>1;if(v.getUint16(end+2*mid)<cp)lo=mid+1;else hi=mid-1}if(lo>=n)return false;const i=lo,s=v.getUint16(start+2*i);if(cp<s)return false;const dd=v.getInt16(delta+2*i),rr=v.getUint16(range+2*i);if(!rr)return ((cp+dd)&65535)!==0;const at=range+2*i+rr+2*(cp-s);if(at+2>len)throw Error("Invalid glyph offset");const gid=v.getUint16(at);return gid!==0&&((gid+dd)&65535)!==0}
 }
 const count=v.getUint32(12);if(16+count*12>len)throw Error("Invalid cmap groups");
 return cp=>{let lo=0,hi=count-1;while(lo<=hi){const i=(lo+hi)>>1,a=16+12*i,s=v.getUint32(a),e=v.getUint32(a+4),g=v.getUint32(a+8);if(cp<s)hi=i-1;else if(cp>e)lo=i+1;else return (fmt===13?g:g+(cp-s))!==0}return false}
}
export async function fontReport(buf,filename,locales,sample=""){
 const r=chars(locales,sample);if(!r.size)throw Error("Choose a language or sample");
 const check=cmapReader(await table(buf,"cmap")),missing=[...r].filter(c=>!check(c.codePointAt(0))).sort((a,b)=>a.codePointAt(0)-b.codePointAt(0));
 return {kind:"font",filename,family:filename.replace(/\.[^.]+$/,""),required:r.size,present:r.size-missing.length,coverage:Math.round(10000*(r.size-missing.length)/r.size)/100,
 missing:missing.map(char=>({char,codepoint:"U+"+char.codePointAt(0).toString(16).toUpperCase().padStart(4,"0"),name:"Unicode character"})),
 locales:locales.map(locale=>{const required=chars([locale]),miss=[...required].filter(c=>!check(c.codePointAt(0)));return {locale,name:names[locale],required:required.size,present:required.size-miss.length,missing:miss}}),
 pass:!missing.length,limitations:"Unicode cmap coverage only. Safari/Chrome shaping and fallback may differ. Browser checks TTF, OTF, WOFF; CLI additionally supports WOFF2."}
}
const type=v=>v===null?"null":Array.isArray(v)?"array":typeof v;
const path=p=>p.length?"/"+p.map(x=>String(x).replaceAll("~","~0").replaceAll("/","~1")).join("/"):"";
const tokens=/\{\{\s*([\p{L}\p{N}_.-]+)\s*\}\}|\$\{\s*([\p{L}\p{N}_.-]+)\s*\}|(?<![\{$])\{\s*([\p{L}\p{N}_.-]+)\s*\}(?!\})|(?<!%)%(?:\d+\$)?[sdif]/gu;
function counts(s){const x=new Map;for(const m of s.matchAll(tokens)){const k=m[1]!==undefined?"{{"+m[1]+"}}":m[2]!==undefined?"${"+m[2]+"}":m[3]!==undefined?"{"+m[3]+"}":m[0];x.set(k,(x.get(k)||0)+1)}return x}
function subtract(a,b){return Object.fromEntries([...a].filter(([k,v])=>v>(b.get(k)||0)).map(([k,v])=>[k,v-(b.get(k)||0)]))}
export function localeReport(a,b){
 const issues=[];let compared=0;
 const issue=(type,p,more={})=>issues.push({type,path:path(p),...more});
 function walk(x,y,p,depth){
  if(depth>100)throw Error("JSON is nested too deeply");
  const tx=type(x),ty=type(y);if(tx!==ty){issue("type_mismatch",p,{expected:tx,actual:ty});return}
  if(tx==="object"){
   const k=Object.keys(x).sort(),q=Object.keys(y).sort();
   for(const z of k)if(!Object.hasOwn(y,z))issue("missing",[...p,z]);
   for(const z of q)if(!Object.hasOwn(x,z))issue("extra",[...p,z]);
   for(const z of k)if(Object.hasOwn(y,z))walk(x[z],y[z],[...p,z],depth+1);
  }else if(tx==="array"){
   for(let i=0;i<Math.min(x.length,y.length);i++)walk(x[i],y[i],[...p,i],depth+1);
   for(let i=y.length;i<x.length;i++)issue("missing",[...p,i]);
   for(let i=x.length;i<y.length;i++)issue("extra",[...p,i]);
  }else{
   compared++;if(tx!=="string")return;
   if(x.trim()&&!y.trim()){issue("empty",p);return}
   const pa=counts(x),pb=counts(y),missing=subtract(pa,pb),extra=subtract(pb,pa);
   if(Object.keys(missing).length||Object.keys(extra).length)issue("placeholder_mismatch",p,{missing,extra});
   if(x===y&&[...x.trim()].length>=8&&/\p{L}/u.test(x))issue("possibly_untranslated",p);
  }
 }
 walk(a,b,[],0);
 const countsMap={};for(const i of issues)countsMap[i.type]=(countsMap[i.type]||0)+1;
 const warnings=(countsMap.extra||0)+(countsMap.possibly_untranslated||0),errors=issues.length-warnings;
 return {kind:"locale",compared,errors,warnings,counts:countsMap,issues,pass:errors===0,limitations:"Extra keys and equal text are warnings. Complex ICU is not fully parsed."}
}
// Validate with JSON.parse, then scan its lexical strings to detect duplicate keys.
// This complements the browser's native parser, which silently keeps the last value.
export function parseStrict(text){
 if(typeof text!=="string"||text.length>2*1024*1024)throw Error("JSON must be a string up to 2 MiB");
 const value=JSON.parse(text);let i=0;const ws=()=>{while(/\s/.test(text[i]||"")&&i<text.length)i++};
 function str(){const start=i++;while(i<text.length){const c=text[i++];if(c==="\\")i++;else if(c==='"')break}return JSON.parse(text.slice(start,i))}
 function scan(d=0){if(d>100)throw Error("JSON is nested too deeply");ws();const c=text[i];
  if(c==="{"){i++;ws();const keys=new Set;if(text[i]==="}"){i++;return}for(;;){ws();const k=str();if(keys.has(k))throw Error("Duplicate JSON property: "+k);keys.add(k);ws();i++;scan(d+1);ws();if(text[i++]==="}")break}}
  else if(c==="["){i++;ws();if(text[i]==="]"){i++;return}for(;;){scan(d+1);ws();if(text[i++]==="]")break}}
  else if(c==='"')str();else{while(i<text.length&&!/[\s,\]}]/.test(text[i]))i++}}
 scan();return value;
}
export async function rankFonts(inputs,locales,sample=""){
 if(!inputs.length||inputs.length>20)throw Error("Choose 1–20 fonts");
 const fonts=[];
 for(const {filename,buffer} of inputs){
  try{fonts.push(await fontReport(buffer,filename,locales,sample))}
  catch(e){fonts.push({filename,error:e.message||"Invalid font"})}
 }
 fonts.sort((a,b)=>Number("error" in a)-Number("error" in b)||(b.coverage??0)-(a.coverage??0)||a.filename.localeCompare(b.filename));
 const full_matches=fonts.filter(x=>x.pass).length;
 return {kind:"font-rank",fonts,full_matches,pass:full_matches>0,limitations:"Rankings compare actual font files, including bundled examples. A full cmap match does not guarantee visual quality or shaping."};
}

// Public demo IDs only; no user text, filenames, or font data are serialized.
export function demoScenario(search) {
 const value = new URLSearchParams(search).get("demo");
 return ["tajik","translations","translations-fixed","font","synthetic"].includes(value) ? value : null;
}
