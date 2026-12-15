import csv,json,random,re,unicodedata,hashlib
from pathlib import Path
from collections import Counter,defaultdict
P=Path(__file__).resolve().parent
S=P/'source'; D=P/'data'; A=P/'audit'
for d in (D,A):d.mkdir(exist_ok=True)
def read(n):
    with (S/n).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write_csv(p,rows):
    with p.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def write_jsonl(n,rows):
    with (D/n).open('w',encoding='utf-8') as f:
        for r in rows:f.write(json.dumps(r,ensure_ascii=False)+'\n')
def norm(s):return ' '.join(re.findall(r'\w+',unicodedata.normalize('NFKC',s).casefold()))
refs=read('references.csv'); priority=read('priority.csv'); splits={k:read(k+'.csv') for k in ('train','validation','test')}
assert len(refs)==211 and len({r['candidate_id'] for r in refs})==211
assert [len(splits[k]) for k in splits]==[184,27,100]
lookup={r['candidate_id']:r for r in refs}
for k in ('train','validation'):
    for r in splits[k]:
        x=lookup[r['candidate_id']];assert (x['original_sentence'],x['source_group'],x['split'])==(r['original_sentence'],r['source_group'],k)
excluded=[r for r in refs if r['review_status']!='AI_REVIEWED_PENDING_HUMAN']
assert len(excluded)==21 and {r['candidate_id'] for r in excluded}=={r['candidate_id'] for r in priority}
eligible=sorted([r for r in refs if r['split']=='train' and r not in excluded],key=lambda r:r['candidate_id'])
val=sorted([r for r in refs if r['split']=='validation' and r not in excluded],key=lambda r:r['candidate_id'])
assert len(eligible)==165 and len(val)==25
train=sorted(random.Random(42).sample(eligible,160),key=lambda r:r['candidate_id'])
selected={r['candidate_id'] for r in train}; reserve=[r for r in eligible if r['candidate_id'] not in selected]
test=splits['test']; groups=[train,val,test]
allrows=sum(groups,[])
assert len({r['candidate_id'] for r in allrows})==285
assert len({norm(r['original_sentence']) for r in allrows})==285
for i in range(3):
    for j in range(i):assert not ({r['source_group'] for r in groups[i]} & {r['source_group'] for r in groups[j]})
pilot=json.loads((S/'pilot_manifest.json').read_text()); pilot_ids=set(pilot['train_ids']+pilot['validation_ids'])
assert not pilot_ids & {r['candidate_id'] for r in test}
assert all(r['pilot_source']=='False' for r in test)
PFX=pilot['prompt']
def prompt(r):return [{'role':'user','content':PFX+r['original_sentence']}]
def pair(r,t):return {'prompt':prompt(r),'completion':[{'role':'assistant','content':t}]}
def targets(r):
    a=[r[f'reference_{i}'] for i in (1,2,3)];assert all(t.strip() for t in a) and len(set(map(norm,a)))==3;return a
rng=random.Random(42); choices={r['candidate_id']:rng.randrange(3) for r in train}
sr=[pair(r,targets(r)[choices[r['candidate_id']]]) for r in train]
mr=[pair(r,t) for r in train for t in targets(r)]
# Same validation examples and fixed first reference in both conditions, as in pilot.
v=[pair(r,targets(r)[0]) for r in val]
t=[{'sentence_id':r['candidate_id'],'prompt':prompt(r)} for r in test]
for n,rows in [('train_sr.jsonl',sr),('train_mr.jsonl',mr),('validation.jsonl',v),('test.jsonl',t)]:write_jsonl(n,rows)
# Independent readback: check source counts and SR subset of MR.
def load(n):return [json.loads(l) for l in (D/n).read_text().splitlines()]
def src(r):return r['prompt'][0]['content']
def tgt(r):return r['completion'][0]['content']
a,b,c,d=map(load,['train_sr.jsonl','train_mr.jsonl','validation.jsonl','test.jsonl'])
assert list(map(len,[a,b,c,d]))==[160,480,25,100]
assert set(Counter(map(src,a)).values())=={1} and set(Counter(map(src,b)).values())=={3}
assert set(map(src,a))==set(map(src,b))
assert {(src(x),tgt(x)) for x in a}<={(src(x),tgt(x)) for x in b}
assert len({(src(x),norm(tgt(x))) for x in b})==480
assert not set(map(src,a))&set(map(src,c)) and not set(map(src,a))&set(map(src,d)) and not set(map(src,c))&set(map(src,d))
write_csv(A/'excluded_21.csv',excluded);write_csv(A/'reserve_5.csv',reserve)
write_csv(A/'selected_train.csv',[dict(r,sr_reference_index=choices[r['candidate_id']]+1) for r in train]);write_csv(A/'selected_validation.csv',val);write_csv(A/'selected_test.csv',test)
report={'status':'prepared_not_source_verified','seed':42,'counts':{'train_sr':len(a),'train_mr':len(b),'validation':len(c),'test':len(d),'excluded':len(excluded),'reserve':len(reserve)},'source_groups':[len({r['source_group'] for r in g}) for g in groups],'source_image_verified':Counter(r['source_image_verified'] for r in allrows),'expected_updates':{'SR_9_epochs':180,'MR_3_epochs':180},'sha256':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(D.glob('*.jsonl'))}}
(A/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(report,indent=2))
