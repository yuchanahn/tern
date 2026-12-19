# Interpreter vs native on the largest test input of each solution (best of 3).
import os, subprocess, sys, time, glob, json
L="/mnt/project-files/llm-lang"
rows=[]
for sset, d in [("bench", L+"/eval/v1-run1-bench/tern/attempt2"),("bench2", L+"/eval/v1-run1/tern/attempt2")]:
    for sol in sorted(glob.glob(d+"/*.tn")):
        k=os.path.basename(sol)[:-3]
        td=f"{L}/{sset}/problems/{k}/tests"
        ins=sorted(glob.glob(td+"/*.in"), key=os.path.getsize)
        if not ins: continue
        inp=open(ins[-1],"rb").read()
        subprocess.run(["sh", L+"/compiler/tern", sol], input=b"", capture_output=True)  # warm the cache
        def best(cmd):
            b=1e9
            for _ in range(3):
                t=time.time(); p=subprocess.run(cmd,input=inp,capture_output=True); b=min(b,time.time()-t)
            return b, p.stdout
        ti,oi=best([sys.executable, L+"/v1/tern.py", sol]); tn,on=best(["sh", L+"/compiler/tern", sol])
        rows.append((k, round(ti,3), round(tn,3), oi==on))
rows.sort(key=lambda r:-r[1])
for r in rows: print(*r)
si=sum(r[1] for r in rows); sn=sum(r[2] for r in rows)
print("total", round(si,2), round(sn,2), "same output:", all(r[3] for r in rows))

