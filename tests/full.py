from run import *
JS='''(async()=>{const d=createEngine("duckdb");await d.init();const t="id,when,amt\\n1,2024-03-15,2.55\\n2,2023-01-01,-2.55\\n";
const spec=()=>({format:"csv",fileName:"f.csv",buffer:new TextEncoder().encode(t),csvText:t,firstRowHeader:true,skipRows:0});
await d.loadFile(spec());dataState.hasSource=true;await d.loadSecondarySource("r",spec());dataState.secondarySources=[{id:"r",name:"r",columns:await d.getSecondarySourceColumns("r"),steps:[]}];
const out=[];const run=async(name,step,pick,want)=>{try{const got=pick((await selfTestDuckDBResult([step])).rows).map(String).join();out.push([name,got===want,got])}catch(e){out.push([name,false,e.message])}};
const last=r=>r.map(x=>x[x.length-1]),amt=r=>r.map(x=>x[2]);
await run("add column",{type:"add_column",data:{name:"x",expr:'"id" * 2'}},last,"2,4");
await run("conditional",{type:"conditional_column",data:{name:"c",condition:'"id" > 1',thenValue:"a",elseValue:"b",valueType:"text"}},last,"b,a");
await run("date part",{type:"date_part",data:{name:"y",column:"when",part:"year"}},last,"2024,2023");
await run("round floor",{type:"round_number",data:{column:"amt",decimals:1,mode:"floor"}},amt,"2.5,-2.6");
await run("append",{type:"append",data:{rightSource:"r"}},r=>[r.length],"4");
await d.loadFile(spec());await dataState.conn.query("CREATE TABLE victim AS SELECT 1 a");let info="",blocked=true;for(const expr of ["1; DROP TABLE victim","1) AS z FROM (SELECT 1); DROP TABLE victim; SELECT (1"]){const r=await selfTestDuckDBResult([{type:"add_column",data:{name:"z",expr}}]);info+=r.error+" ";blocked=blocked&&/Only one expression/.test(r.error||"")}try{await dataState.conn.query("SELECT * FROM victim")}catch(e){blocked=false}
out.push(["multi statement blocked",blocked,info]);return out})()'''
with sync_playwright() as p:
    b,pg=boot(p); pg.goto('http://localhost/index.html'); pg.wait_for_function('!!window.__ev')
    out=pg.evaluate('s=>window.__ev(s)',JS); b.close()
for n,ok,info in out: print('PASS' if ok else 'FAIL',n,'' if ok else info[:200])
sys.exit(0 if all(x[1] for x in out) else 1)
