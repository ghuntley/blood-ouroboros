import json
def encode(s):
 return '(C)'+"(z4+C)".join("{'"+x+"'}" for x in s.split("'"))+'\n'
wrap={'stacksq':encode}
labels={'stacksq':['Stacks of Queues','Nested stack and queue operation, G/T transfers, arithmetic, reversal, modes and character literals / CPython WASI']}
controls=[('(53(T4*G))', '12 5'), ("{'Hello'C}", 'Hello'), ('(97-)', '2'), ('{a3-}', '-7')]
negative='(123'
def register(reg):reg('stacksq',"python",["-B","/tools/spire48658b/main.py"],controls,'esolangs.org/w/index.php?title=Stacks_of_Queues&oldid=156828')
