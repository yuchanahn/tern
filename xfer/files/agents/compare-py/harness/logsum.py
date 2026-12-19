import json,sys,collections
for f in sys.argv[1:]:
    c=collections.Counter(); oc=collections.Counter(); n=0; err=0; ic=0; out=0
    for l in open(f):
        r=json.loads(l); n+=1; err+=r.get("error",False); ic+=r.get("in_chars",0); out+=r.get("out_chars") or 0
        c[r["tool"]]+=1; oc[r["tool"]]+=r.get("out_chars") or 0
    print(f, f"calls={n} errors={err} in={ic} out={out}", dict(c), "out_by_tool", dict(oc))
