a = 1
w = 6
x = 3.14159
s = "str"
print(f"{x:>{w}.2f}|{x:^{w+4}}|{ {'k': 1}['k'] }|{a:{w}}|{{lit}}|{s!r}|{a == 1}")
print(f"{a ? 'yes' : 'no'}", "plain {a} stays", 'single {a}', "{}".format(5), "%05.1f" % x)
