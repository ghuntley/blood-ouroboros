import json
def encode(s):
 assert s.isascii() and s.endswith('\n')
 token="Qz19Q"
 assert token not in s
 run="\\"*8
 return 'select '+json.dumps(s[:-1].replace(run,token))+'.replaceAll('+json.dumps(token)+', '+json.dumps(run)+')\n' 
wrap={'dotql19':encode}
labels={'dotql19':['.QL','Finite relational range queries and single-column projection / CPython WASI']}
controls=[('from int x where x = [1..4] and x > 2 select x * x','9\n16\n'),('from int x, int y where x = [1..3] and y = [1..3] and x < y select x + y','3\n4\n5\n'),('select "hi".length()','2\n'),('select "abc" + "d"','abcd\n')]
controls.append(('select "ababc".replaceAll("ab", "X")','XXc\n'))
reject='from int x where x > 0 select x'
def register(reg):reg('dotql19','python',['-B','/tools/arc49719a/query.py'],controls,'codeql.github.com/docs/ql-language-reference/queries/')
