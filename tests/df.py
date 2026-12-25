from run import *
import json
old=serve
def serve2(route):
    if route.request.url.split('?')[0] in('http://localhost/','http://localhost/index.html'):
        s=open(R+'/index.html').read(); i=s.rindex('</script>')
        return route.fulfill(body=s[:i]+'window.__ev=c=>eval(c);\n'+s[i:],content_type='text/html')
    old(route)
import run; run.serve=serve2
JS='''(async()=>{const [csv,cases,express]=%s;const d=createEngine('duckdb'),a=createEngine(express);await d.init();
const o=()=>({format:'csv',fileName:'m.csv',buffer:new TextEncoder().encode(csv),csvText:csv,firstRowHeader:true,skipRows:0});
await d.loadFile(o());dataState.hasSource=true;await a.loadFile(o());const rt='zip,id,city\\n00123,1,Boston\\n00123,4,Dup\\n02134,2,Allston\\n77777,9,Nowhere\\n,,Blank\\n';for(const e of [d,a]){await e.loadSecondarySource('r',{format:'csv',fileName:'r.csv',buffer:new TextEncoder().encode(rt),csvText:rt,firstRowHeader:true,skipRows:0});if(e===d)dataState.secondarySources=[{id:'r',name:'r',columns:await d.getSecondarySourceColumns('r'),steps:[]}]}const out=[];
for(const [label,steps] of cases){try{const r=await runSelfTestParityCase({label,steps,ordered:label.startsWith('sort')},d,a);if(!r.pass)out.push(label+': '+r.reason)}catch(e){out.push(label+' THREW '+e.message)}}
return out})()'''
CSV='id,zip,big,name,amt,day\n1,00123,9007199254740993,Ann,1.50,2024-01-05\n2,02134,12,"O\'Neil, Bo",,2024-02-30\n3,,9007199254740995,"multi\nline",-3,05/03/2024\n4,00123,,émile,1e3,\n4,00123,,émile,1e3,\n5,99999,7,=1+1,abc,2023-12-31\n6,00123,11,Zed,2,2024-01-01\n,,,,,\n'
def S(t,**d): return {'type':t,'data':d}
C=[['load',[]]]
for c in ['id','zip','big','name','amt','day']:
    for dr in ['asc','desc']: C.append([f'sort {c} {dr}',[S('sort',column=c,direction=dr,nullsLast=True)]])
    C.append([f'fill {c}',[S('fill',columns=[c],direction='down')]])
    for t in ['BIGINT','DOUBLE','DATE','VARCHAR','BOOLEAN']: C.append([f'type {c} {t}',[S('change_type',column=c,targetType=t)]])
for c,op,v in [('amt','>','0'),('name','contains','É'),('zip','=','00123'),('big','=','9007199254740993'),('name','!=','Ann'),('amt','<=','1.5'),('day','>','2024-01-01'),('name','contains','_'),('id','=','4.0')]:
    C.append([f'filter {c}{op}{v}',[S('filter',column=c,mode='operator',operator=op,value=v)]])
C+=[['group sum big',[S('group_by',groupColumns=['zip'],aggregations=[{'column':'big','fn':'sum','name':'s'},{'column':'big','fn':'avg','name':'m'},{'column':'big','fn':'max','name':'x'}])]],['pivot big sum',[S('pivot',onColumn='zip',valueColumn='big',fn='sum',groupColumns=['id'])]],['pivot big avg',[S('pivot',onColumn='zip',valueColumn='big',fn='avg',groupColumns=['id'])]],['pivot big min',[S('pivot',onColumn='zip',valueColumn='big',fn='min',groupColumns=['id'])]],['pivot big max',[S('pivot',onColumn='zip',valueColumn='big',fn='max',groupColumns=['id'])]],['pivot big flat',[S('pivot',onColumn='zip',valueColumn='big',fn='sum',groupColumns=[])]],['dedupe',[S('remove_duplicates',columns=[])]],['blank',[S('remove_blank_rows')]],['running big',[S('running_total',column='big',orderBy='',name='r',partitionBy=[])]],['split',[S('split_column',column='name',delimiter=',',mode='columns',maxParts=2,keepOriginal=True)]],['merge',[S('merge_columns',columns=['zip','name'],separator='-',name='m',keepOriginal=True)]],['promote',[S('promote_headers')]]]
C+=[['index',[S('index_column',name='ix',start=1)]],['limit',[S('limit',count=3,offset=1)]],['select',[S('select_columns',columns=['name','id'])]],['remove',[S('remove_columns',columns=['zip'])]],['duplicate',[S('duplicate_column',column='name')]],['rename',[S('rename_column',column='name',newName='n2')]],['trim',[S('trim_clean',columns=['name','zip'])]],['unpivot',[S('unpivot',columns=['zip','amt'],nameColumn='k',valueColumn='v')]],['delete',[S('delete_rows',rids=[1,3])]]]
for m in ['upper','lower','title']: C.append([f'case {m}',[S('change_case',columns=['name'],mode=m)]])
for m in ['before','after']:
    for c,dl in [('name',','),('name',' '),('day','-')]: C.append([f'extract {m} {c} {dl}',[S('extract_text',column=c,mode=m,delimiter=dl,name='e')]])
C.append(['extract range',[S('extract_text',column='name',mode='range',start=2,length=3,name='e')]])
C.append(['extract regex',[S('extract_text',column='day',mode='regex',pattern=r'(\d{4})',name='e')]])
for f,r in [('Ann','Bo'),('1','x'),('00123','7')]:
    for c in ['name','zip','id','big']: C.append([f'replace {c} {f}',[S('replace_values',column=c,find=f,replace=r,scope='value')]])
for m in ['rank','dense_rank','row_number']:
    for c in ['id','amt','big']: C.append([f'rank {m} {c}',[S('rank',column=c,direction='desc',mode=m,name='r',partitionBy=[])]])
for jt in ['left','inner','right','full','left_semi','left_anti']:
    for k in ['zip','id']: C.append([f'join {jt} {k}',[S('join',rightSource='r',leftKey=k,rightKey=k,joinType=jt,matchMode='exact',extraKeys=[],bring=None,prefix='r_')]])
with sync_playwright() as p:
    for ex in ['arquero','frame']:
        b,pg=boot(p); pg.goto('http://localhost/index.html'); pg.wait_for_function('!!window.__ev')
        out=pg.evaluate('s=>window.__ev(s)',JS%json.dumps([CSV,C,ex])); print(ex,len(C)-len(out),'/',len(C)); print('\n'.join(x[:170] for x in out)); b.close(); bad=globals().get('bad',0)+len(out)
sys.exit(1 if bad else 0)
