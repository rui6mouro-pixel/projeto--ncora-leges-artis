// Test actual script in a minimal DOM simulation, without network.
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const source = fs.readFileSync(require("node:path").join(__dirname, "../assets/audit.js"), "utf8");
const mk = (extra={}) => ({events:{}, addEventListener(name,fn){this.events[name]=fn;}, ...extra});
const selects = Array.from({length:10},(_,i)=>mk({value:"unknown",dataset:{audit:"A"+String(i+1).padStart(2,"0")}}));
const counts = Object.fromEntries(["yes","partial","no","unknown","na"].map(s=>[s,{textContent:""}]));
const reset=mk({hidden:true}), exp=mk({hidden:true});
const prints=["plan","review","audit","invalid"].map(print=>mk({dataset:{print},hidden:true}));
const jsOnly=[reset,exp,...prints];
let blob, downloaded=false, printed=false; const classes=new Set();
const document={
 querySelectorAll(q){return q==="select[data-audit]"?selects:q===".requires-js"?jsOnly:prints},
 querySelector(q){return counts[q.match(/"([^"]+)"/)[1]]},
 getElementById(id){return id==="reset-audit"?reset:exp},
 createElement(){return {click(){downloaded=true;assert.equal(this.download,"ancora-audit.csv")},remove(){}}},
 body:{append(){},classList:{add(x){classes.add(x)},remove(...x){x.forEach(v=>classes.delete(v))}}}
};
const window={events:{},addEventListener(k,v){this.events[k]=v},print(){printed=true},setTimeout(fn){fn()}};
const URL={createObjectURL(b){blob=b;return "blob:test"},revokeObjectURL(){}};
vm.runInNewContext(source,{document,window,URL,Blob});
assert.equal(counts.unknown.textContent,"10");
assert.ok(jsOnly.every(el=>!el.hidden));
selects[0].value="yes";selects[0].events.change();
selects[1].value="partial";selects[1].events.change();
assert.equal(counts.yes.textContent,"1");assert.equal(counts.partial.textContent,"1");assert.equal(counts.unknown.textContent,"8");
exp.events.click(); assert.ok(downloaded);
blob.text().then(text=>{assert.ok(text.startsWith("item_id,status\r\nA01,yes\r\nA02,partial")); reset.events.click(); assert.equal(counts.unknown.textContent,"10"); for(const b of prints.slice(0,3)){ printed=false; b.events.click(); assert.ok(printed&&classes.size===1&&classes.has("print-"+b.dataset.print));window.events.afterprint();assert.equal(classes.size,0); } printed=false; prints[3].events.click();assert.equal(printed,false);console.log("PASS: status counts, CSV export, reset and print control");}).catch(e=>{console.error(e);process.exit(1)});
