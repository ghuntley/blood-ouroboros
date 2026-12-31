import json
def encode(s):
 assert s.endswith('\n')
 return 'print(NULL, '+json.dumps(s[:-1])+')\n'
wrap={'scipl':encode}
labels={'scipl':['SCiPL','Single global scope, local broadcast assignment, simple arithmetic, JSON string escapes and print with NULL terminator / CPython WASI']}
controls=[('local x,y = 5\nprint(NULL, x*y)', '25\n'), ('local a,b = 9\na=7\nprint(NULL, b-a)', '2\n'), ('print(NULL, "Hi")', 'Hi\n')]
negative='print(NULL, bad)'
def register(reg):reg('scipl',"python",["-B","/tools/spire48658c/main.py"],controls,'esolangs.org/w/index.php?title=SCiPL&oldid=116640')
