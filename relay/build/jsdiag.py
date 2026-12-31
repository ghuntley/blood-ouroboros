"""Exercise diagnostic rejection in the QuickJS Ahadu and LSL adapters."""
from test import command
from subprocess import run

bad=[
 ('ahadu','ጻፍ("hi")\nጻፍ(1/0)'),
 ('ahadu','ጻፍ("hi")\nጻፍ(missing)'),
 ('ahadu','ጻፍ("hi")\nጻፍ('),
 ('ahadu','ጻፍ("hi")\n"'),
 ('lsl','default{state_entry(){llSay(0,"hi");}} #####'),
 ('lsl','default{state_entry(){llSay(0,"hi");llSay(1,"private");}}'),
]
for i,(name,src) in enumerate(bad,1):
 p=run(command(name),input=src.encode(),capture_output=True,timeout=20)
 if p.returncode!=1 or p.stdout or not p.stderr:
  raise ValueError((name,p.returncode,p.stdout[:60],p.stderr[:80]))
 print('REJECT',name,i,p.stderr.decode().splitlines()[0])
