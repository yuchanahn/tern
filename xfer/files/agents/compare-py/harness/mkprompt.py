import sys
rnd, task, side = sys.argv[1:4]
D = f"/work/{rnd}/{task}-{side}"
p = open(f"/home/user/harness/prompt-{side}.md").read()
spec = open(f"/home/user/harness/tasks/{task}/spec.md").read().strip()
print(p.replace("{SPEC}", spec).replace("{D}", D))
