import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { chars, fontReport, localeReport, parseStrict, demoScenario } from "./core.mjs";
const demo=await readFile(new URL("demo.ttf",import.meta.url));
const font=demo.buffer.slice(demo.byteOffset,demo.byteOffset+demo.byteLength);
test("Tajik, Russian and Kazakh alphabets",()=>{assert.equal(chars(["tg"]).size,70);assert.equal(chars(["kk"]).size,84);assert.equal(chars(["tg","ru","kk"]).size,92)});
test("earlier missing glyph issue",()=>{assert.deepEqual([...chars([],"и\u0304")],["ӣ"])});
test("synthetic font: English passes, Tajik missing",async()=>{const r=await fontReport(font,"demo.ttf",["en","tg"]);assert.equal(r.present,52);assert.equal(r.missing.length,70);assert.equal(r.pass,false);assert(r.missing.some(c=>c.char==="Ӣ"))});
test("sample text checks glyph 0 and astral char",async()=>{const r=await fontReport(font,"demo.ttf",[],"Aa𐀀");assert.equal(r.present,2);assert.equal(r.missing[0].codepoint,"U+10000")});
test("rejects malformed font",async()=>{await assert.rejects(fontReport(new ArrayBuffer(12),"broken.ttf",["en"]))});
test("localization keys, variables, arrays, and boolean types",()=>{const r=localeReport({n:{aa:"Hello {who}",bb:"Text",cc:"Same words"},arr:[1,2],"weird/key":"x"},{n:{aa:"Привет",cc:"Same words",extra:3},arr:[true],extra:true});assert.equal(r.errors,5);assert.equal(r.warnings,3);assert(r.issues.some(x=>x.path==="/weird~1key"))});
test("duplicate keys including Unicode escapes",()=>{assert.throws(()=>parseStrict('{"x":1,"\\u0078":2}'),/Duplicate/);assert.deepEqual(parseStrict('{"a":[{"x":1},{"x":2}]}'),{a:[{x:1},{x:2}]})});
test("prototype-like keys handled as ordinary properties",()=>{const r=localeReport(parseStrict('{"__proto__":"x"}'),{});assert.equal(r.issues[0].path,"/__proto__")});
test("rank actual candidate fonts and handle invalid data",async()=>{
 const {rankFonts}=await import('./core.mjs'), m=await readFile(new URL("demo-multilingual.ttf",import.meta.url));
 const result=await rankFonts([{filename:"Latin",buffer:font},{filename:"Complete",buffer:m.buffer.slice(m.byteOffset,m.byteOffset+m.byteLength)},{filename:"Broken",buffer:new ArrayBuffer(3)}],["en","tg"]);
 assert.equal(result.full_matches,1);assert.equal(result.fonts[0].filename,"Complete");assert.equal(result.fonts[0].coverage,100);assert(result.fonts[2].error);
});

test("placeholder delimiters are preserved in EN→TG translations",()=>{
  for(const [source,translated,expected] of [
    ["Hello, {name}!","Салом, {name}!",true],
    ["Hello, {name}!","Салом, {{name}}!",false],
    ["Hello, {name}!","Салом, ${name}!",false],
    ["Hello, {{name}}!","Салом, {name}!",false],
    ["Hello, ${name}!","Салом, {{name}}!",false],
    ["Hello, {{ name }}!","Салом, {{name}}!",true],
    ["Hello, ${ name }!","Салом, ${name}!",true],
    ["Hello, {name} {name}!","Салом, {name}!",false],
    ["Hello, {first} {last}!","Салом, {last} {first}!",true],
    ["Hello, %2$s!","Салом, %2$d!",false]
  ]) assert.equal(localeReport({welcome:source},{welcome:translated}).pass,expected,source+" → "+translated);
  const issue=localeReport({welcome:"Hello, {name}!"},{welcome:"Салом, {{name}}!"}).issues[0];
  assert.deepEqual(issue.missing,{"{name}":1});assert.deepEqual(issue.extra,{"{{name}}":1});
});

test("public demo IDs are allowlisted",()=>{assert.equal(demoScenario("?demo=tajik"),"tajik");assert.equal(demoScenario("?demo=translations-fixed"),"translations-fixed");assert.equal(demoScenario("?demo=https://evil.example"),null);assert.equal(demoScenario("?demo=private-text"),null);assert.equal(demoScenario(""),null)});
test("real OFL Tajik sample: Fira Sans covers all letters, Unbounded lacks six pairs",async()=>{
 const {rankFonts}=await import("./core.mjs");const files=await Promise.all(["unbounded.ttf","fira-sans-regular.ttf"].map(async filename=>{const f=await readFile(new URL("fonts/"+filename,import.meta.url));return {filename,buffer:f.buffer.slice(f.byteOffset,f.byteOffset+f.byteLength)}}));
 const r=await rankFonts(files,["tg"],"Ғғ Ӣӣ Ққ Ӯӯ Ҳҳ Ҷҷ");assert.equal(r.fonts[0].filename,"fira-sans-regular.ttf");assert.equal(r.fonts[0].coverage,100);assert.equal(r.fonts[1].coverage,82.86);assert.equal(r.fonts[1].missing.length,12);assert.deepEqual(new Set(r.fonts[1].missing.map(x=>x.char)),new Set([..."ҒғӢӣҚқӮӯҲҳҶҷ"]));
});

// Minimal synthetic sfnt with a format-12 Unicode cmap for parser regression tests.
function syntheticCmap(glyphs){
 const cps=[...new Set([...glyphs].map(c=>c.codePointAt(0)))].sort((a,b)=>a-b);
 const n=cps.length,offset=28,len=12+16+12*n,buf=new ArrayBuffer(offset+len),d=new DataView(buf);
 d.setUint32(0,0x00010000);d.setUint16(4,1);d.setUint32(12,0x636d6170);
 d.setUint32(20,offset);d.setUint32(24,len);
 d.setUint16(offset+2,1);d.setUint16(offset+4,3);d.setUint16(offset+6,10);d.setUint32(offset+8,12);
 const f=offset+12;d.setUint16(f,12);d.setUint32(f+4,16+12*n);d.setUint32(f+12,n);
 cps.forEach((c,i)=>{const p=f+16+12*i;d.setUint32(p,c);d.setUint32(p+4,c);d.setUint32(p+8,i+1)});
 return buf;
}
test("Uzbek 2027 preview is opt-in and reports the eight new letters",async()=>{
 const legacy=new Set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyzʻʼ"), revised=chars(["uz-2027"]);
 assert.deepEqual(chars(["uz"]),legacy);assert.equal(revised.size,57);
 assert.deepEqual(new Set([...revised].filter(x=>!legacy.has(x))),new Set("ĞğÖöŞşÇç"));
 assert.deepEqual(new Set([...legacy].filter(x=>!revised.has(x))),new Set("CcWwʻ"));
 const old=syntheticCmap(legacy);
 assert.equal((await fontReport(old,"old.ttf",["uz"])).pass,true);
 const r=await fontReport(old,"old.ttf",["uz-2027"]);
 assert.deepEqual([r.present,r.required,r.pass],[49,57,false]);
 assert.deepEqual(new Set(r.missing.map(x=>x.char)),new Set("ĞğÖöŞşÇç"));
 assert.equal((await fontReport(syntheticCmap(revised),"new.ttf",["uz-2027"])).pass,true);
 assert.deepEqual(chars([],"O\u0308 G\u0306 S\u0327 C\u0327"),new Set("ÖĞŞÇ"));
 assert.deepEqual(chars(["uz-2027"],"CcWwʻ"),new Set([...legacy,...revised]));
 const html=await readFile(new URL("index.html",import.meta.url),"utf8");
 assert.equal((html.match(/value="uz-2027"/g)||[]).length,2);
 assert(!html.includes('value="uz-2027" checked'));
});
