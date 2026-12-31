def emit(s):
 assert s.endswith('\n') and '\r' not in s
 return ''.join('SAY "'+line.replace('"','""')+'"\n' for line in s[:-1].split('\n'))
wrap={'scrum':emit}
labels={'scrum':['Scrum','Independent Scrum procedural subset / QuickJS']}
def register(reg):
 reg('scrum','qjs',['--std','--script','/tools/comet06c.js'],[
 ('name IS "Jay"\nSAY "Hello, " AND name','Hello, Jay\n'),
 ('sum IS 0\nI WANT TO ITERATE i FOR RANGE 1 TILL 7\nsum IS sum + i\nEND OF ITERATION\nSAY sum * 2','42\n'),
 ('a IS 2\nI WANT TO ITERATE a < 5\nSAY a\na IS a + 1\nEND OF ITERATION','2\n3\n4\n'),
 ('a IS 9\nIF a = 8\nSAY 0\nELSEIF a % 3 = 0\nSAY 1\nELSE\nSAY 2\nEND IF','1\n'),
 ('SAY (5 + 8) // 3\nSAY !false','4\ntrue\n'),
 (emit('hello "x"\n\n'),'hello "x"\n\n')
 ],'github.com/janvanwassenhove/scrum/blob/HEAD/docs/LANGUAGE-REFERENCE.md')
bad=[b'SAY absent',b'SAY 1 / 0',b'IF true\nSAY 1',b'SAY "oops']
