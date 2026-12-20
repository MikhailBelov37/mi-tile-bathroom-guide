// Exercise the exact inline calculation engine served by Pages using Node's standard library.
const {readFileSync}=require("node:fs");
const assert=require("node:assert/strict");
const vm=require("node:vm");
const html=readFileSync(__dirname+"/calculators.html","utf8");
const js=html.split("<script>")[1].split("</script>")[0];
const sandbox={document:{getElementById(){return {}}}};
const ctx=vm.createContext(sandbox);
vm.runInContext(js.replace('if(typeof document!=="undefined") start();',''),ctx);
const {MODELS,calculate,defaults,fields,resultHTML}=vm.runInContext("({MODELS,calculate,defaults,fields,resultHTML})",ctx);
let checks=0;
function eq(a,b){assert.deepStrictEqual(JSON.parse(JSON.stringify(a)),b);checks++}
function run(key,changed={}){
  const model=MODELS[key];
  return calculate(model,{...defaults(model),...changed});
}
function fail(k,v){assert.throws(()=>run(k,v));checks++}
function totals(k,v){return run(k,v).metrics.map(m=>m.total)}
function codes(k,v,i=0){return run(k,v).metrics[i].rows.map(r=>r.unit?.split(" ")[0]).filter(Boolean)}
eq(Object.keys(MODELS).length,6);
for(const [key,m] of Object.entries(MODELS)){
  eq(new Set(fields(m).map(f=>f.key)).size,fields(m).length);
  eq(/NaN|Infinity|undefined|null/.test(resultHTML(run(key))),false);
  for(const f of fields(m)){
    if(f.when)continue;
    fail(key,{[f.key]:f.items?"not-an-option":"-1"});
    if(!f.items)fail(key,{[f.key]:"NaN"});
  }
}
eq(totals("conversion"),[[8730,13840]]);
eq(run("conversion").metrics[0].notes[0].includes("2 in"),true);
eq(run("conversion",{depth:36}).metrics[0].info,"88 sq ft of walls · 15 sq ft of pan");
eq(codes("conversion",{depth:36}).includes("W067"),false);
eq(codes("conversion",{depth:37}).includes("W067"),true);
eq(codes("conversion",{entry:"flush",glass:"simple",buy:1500}).filter(x=>["W052","W053","W081","W082"].includes(x)),["W053","W082"]);
eq(totals("conversion",{glass:"simple",buy:1500}),[[12230,18340]]);
eq(totals("conversion",{glass:"stock",buy:1500}),[[11730,17840]]);
fail("conversion",{openings:80});
fail("conversion",{depth:""});
eq(totals("curbless"),[[1700,3450],[3200,5800]]);
eq(run("curbless",{linear:"both"}).delta,"$1,500 – $2,350 added in B");
eq(totals("curbless",{linear:"flush",extra:300}),[[1700,3450],[4500,7100]]);
eq(totals("formats"),[[3500,4500],[4500,6000]]);
eq(totals("formats",{surface:"floor",aprice:50,bprice:65}),[[2500,4000],[4520,5520]]);
eq(run("formats",{area:0.3,abox:0.1,aspare:0}).metrics[0].info.startsWith("3 cartons"),true);
eq(run("formats",{bprice:40}).delta,"Incomplete comparison");
eq(run("formats",{area:100.01}).metrics[0].info.startsWith("11 cartons"),true);
fail("formats",{abox:0});
fail("formats",{area:"1e5"});
fail("formats",{area:1.005});
eq(totals("extras",{selected:950,fee:"included",feeprice:700}),[[20150,20150]]);
eq(totals("extras",{selected:650,credit:100,repair:"extra",repairprice:300}),[[20050,20050]]);
eq(totals("extras",{selected:0}),[[19200,19200]]);
eq(run("extras",{reserve:10}).delta,"$22,000 with reserve");
eq(run("extras").metrics[0].notes.length,4);
fail("extras",{base:100,allow:150});
fail("extras",{credit:20200});
fail("extras",{repair:"extra",repairprice:""});
eq(totals("packages"),[[13180,21430],[19230,29480]]);
eq(totals("packages",{aheat:10,bbuy:2500}),[[14800,23130],[19230,29480]]);
eq(codes("packages",{aheat:10}).filter(x=>x==="W048").length,1);
eq(codes("packages",{},1).includes("W081"),false);
eq(run("packages",{agoods:2000,bgoods:2000,abuy:1200}).delta.startsWith("B minus A"),true);
eq(run("packages",{wall:235}).metrics[0].rows.filter(r=>r.unit?.startsWith("W078"))[0].bounds,[450,450]);
fail("packages",{aheat:51});
eq(run("timeline").days,13);
eq(run("timeline",{overlap:3}).days,10);
eq(run("timeline",{inspections:4,overlap:2,delay:1}).days,13);
eq(run("timeline",{base:1,inspections:0}).days,1);
eq(run("timeline",{inspections:4,per:2,overlap:1}).added,7);
eq(resultHTML(run("timeline")).includes("$"),false);
fail("timeline",{overlap:4});
fail("timeline",{base:1,overlap:2});
fail("timeline",{per:0.5});
fail("timeline",{inspections:2.5});
console.log(checks+" calculator checks passed.");
