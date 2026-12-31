import json
def encode(s):
 assert s.isascii() and '\0' not in s and s
 return '~"'+s.replace('"', '"\'34\'"')+'"\'0\'{^!%`\'0\'^_^~},.\n'
wrap={'ewagon':encode}
labels={'ewagon':['EWagon','Dual stack and FIFO storage, separate argument queue, arithmetic, comparisons, nested post-test loops, ASCII and numeric output / CPython WASI']}
controls=[("'6''7'^^*^#.", '42'), ('~"ab"^!^!.', 'ab'), ('`"ab"^!^!.', 'ba'), ("'8''8'^^=^$.", '1\n')]
negative='^'
def register(reg):reg('ewagon',"python",["-B","/tools/spire48658a/main.py"],controls,'esolangs.org/w/index.php?title=EWagon&oldid=77932')
