def emit(s):
 assert '\r' not in s and s.endswith('\n')
 def show(line):
  body=' returnvalue (jseval String.fromCharCode(34)) '.join('string "'+t+'"' for t in line.split('"'))
  return 'show log returnvalue (concat '+body+')\n'
 return head+''.join(show(l) for l in s[:-1].split('\n'))
wrap={'wtfcode28':emit}
labels={'wtfcode28':['WTFCode','WTFCode local string, variable, math and ostream subset / CPython WASI']}
payload='abc xyz\n9\n'
bad=['show log string "no"\n','include local/ostream\nshow log returnvalue (var get x)\n']
head='include local/ostream\ninclude local/string\n'
def register(reg):
 reg('wtfcode28','python',['-B','/tools/spire48628c.py'],[
 (head+'var set string msg "hello"\nshow log returnvalue (upper returnvalue (var get msg))\n','HELLO\n'),
 (head+'show log returnvalue (concat number 1 string "x" number 2)\n','1x2\n'),
 (head+'include local/math\nshow info returnvalue (floor number 4.99)\n','4\n'),
 (emit(payload),payload)],'esolangs.org/w/index.php?title=WTFCode&oldid=107492')
