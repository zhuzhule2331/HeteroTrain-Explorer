#!/usr/bin/env python3
"""Read-only, standard-library exploration CLI. Never starts GPU workers."""
import argparse
import hashlib
import json
import math
import tarfile
from pathlib import Path, PurePosixPath
from collections import Counter

ROOT = Path(__file__).resolve().parent
GIB = 2**30

def budget(parameters, world, resident, context, layers, kv_heads, head_dim, master=True, batch=1):
    if min(parameters, world, layers, kv_heads, head_dim, batch) <= 0 or context < 0 or not 0 <= resident <= parameters/world:
        raise ValueError('invalid budget dimensions')
    return {'scope':'THEORETICAL_STATIC_ONLY_NOT_PHYSICAL_RESIDENCY',
            'global_with_grad_gib': parameters*(8+4*master)/GIB,
            'cpu_with_grad_gib': ((parameters-world*resident)*8+parameters*4*master)/GIB,
            'gpu_per_rank_with_grad_gib': resident*8/GIB,
            'checkpoint_without_grad_gib': parameters*(6+4*master)/GIB,
            'kv_cache_global_gib': 2*layers*kv_heads*head_dim*2*context*batch/GIB}

def parse_records(text):
    decoder = json.JSONDecoder(); events=[]; rejected=0
    for line in text.splitlines():
        s=line.strip()
        if not s.startswith('{'): continue
        i=0
        while i<len(s):
            while i<len(s) and s[i].isspace(): i+=1
            if i==len(s): break
            try: obj,end=decoder.raw_decode(s,i)
            except ValueError: rejected+=1; break
            if isinstance(obj,dict) and 'event' in obj: events.append(obj)
            else: rejected+=1
            i=end
    return events,rejected

def coverage(path):
    events,rejected=parse_records(path.read_text())
    pairs=Counter((str(x.get('event')),str(x.get('rank')),str(x.get('step'))) for x in events)
    return {'scope':'EVENT_COVERAGE_ONLY_NOT_TRAINING_PASS','events':len(events),'rejected_fragments':rejected,'event_rank_step':[{'event':k[0],'rank':k[1],'step':k[2],'count':v} for k,v in sorted(pairs.items())]}

def verify(path):
    # No extraction, no execution; reject unsafe names/types and duplicate names.
    with tarfile.open(path,'r:*') as t:
        members=t.getmembers(); by={}
        for m in members:
            pp=PurePosixPath(m.name)
            if pp.is_absolute() or '..' in pp.parts or m.name in by or not m.isfile():
                raise ValueError(f'unsafe/duplicate/non-file member: {m.name}')
            by[m.name]=m
        invm=by.get('FINAL_INVENTORY.json')
        if not invm or invm.size>16*2**20: raise ValueError('missing/oversized inventory')
        inv=json.load(t.extractfile(invm)); files=inv['files']
        if set(by)-{'FINAL_INVENTORY.json'}!=set(files): raise ValueError('inventory coverage mismatch')
        for name,meta in files.items():
            m=by[name]
            if m.size!=meta['size']: raise ValueError('size mismatch: '+name)
            h=hashlib.sha256()
            with t.extractfile(m) as f:
                for b in iter(lambda:f.read(2**20),b''): h.update(b)
            if h.hexdigest()!=meta['sha256']: raise ValueError('hash mismatch: '+name)
    return {'scope':'ARCHIVE_BYTES_ONLY_NOT_MODEL_WEIGHT_VERIFICATION','status':'PASS','files_verified':len(files),'missing_expected_files':inv.get('missing_expected_files'),'recorded_classification':inv.get('classification')}

def compare(a,b):
    if not all(math.isfinite(v) and v>0 for v in (a,b)): raise ValueError('positive finite times required')
    return {'speedup':a/b,'latency_reduction_pct':100*(1-b/a),'scope':'same workload required; not a statistical test'}

def main():
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='cmd',required=True)
    b=sub.add_parser('budget'); b.add_argument('--parameters',type=int,default=8189195264);b.add_argument('--world',type=int,default=2);b.add_argument('--resident',type=int,default=1543571456,help='GPU resident local parameters per rank');b.add_argument('--context',type=int,default=40960);b.add_argument('--layers',type=int,default=36);b.add_argument('--kv-heads',type=int,default=8);b.add_argument('--head-dim',type=int,default=128);b.add_argument('--batch',type=int,default=1);b.add_argument('--no-master',action='store_true')
    v=sub.add_parser('verify');v.add_argument('archive',type=Path)
    e=sub.add_parser('events');e.add_argument('log',type=Path)
    c=sub.add_parser('compare');c.add_argument('baseline',type=float);c.add_argument('candidate',type=float)
    sub.add_parser('metrics')
    a=p.parse_args()
    if a.cmd=='budget': out=budget(a.parameters,a.world,a.resident,a.context,a.layers,a.kv_heads,a.head_dim,not a.no_master,a.batch)
    elif a.cmd=='verify': out=verify(a.archive)
    elif a.cmd=='events': out=coverage(a.log)
    elif a.cmd=='compare': out=compare(a.baseline,a.candidate)
    else: out=json.loads((ROOT/'data/recorded_metrics.json').read_text())
    print(json.dumps(out,indent=2,ensure_ascii=False,allow_nan=False))

if __name__=='__main__': main()
