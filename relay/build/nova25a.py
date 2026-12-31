import re
def ursa(s):
 parts=re.split(r'(["\\\x00-\x1f])',s)
 return 'out '+' '.join('(chr '+str(ord(t))+')' if i%2 else '"'+t+'"' for i,t in enumerate(parts) if t or not s)+' console\n'
def halon(s):
 assert s.endswith('\n')
 delim="'Q'"
 while delim in s:delim=delim[:-1]+"Q'"
 return 'echo '+delim+s[:-1]+delim+';\n'
wrap={'ursa':ursa,'halon':halon}
labels={'ursa':['Ursa','Ursa typed assignments and console streams / Python WASI'],'halon':['Halon','Halon Scripting Language REPL subset / Python WASI']}
tests={'ursa':[('decl int x y\nset x 7\nset y (int (* x 6))\nout y endl console','42\n'),('decl string s\nset s (+ "a" (chr 98))\nout (upper s) (ord "A") console','AB65'),(ursa('a"\\\nb'),'a"\\\nb')],
'halon':[('$n = 3; while ($n > 0) { echo "row $n"; $n -= 1; }','row 3\nrow 2\nrow 1\n'),('$x = 7; if ($x == 7) echo "yes " . (6 * $x); else echo "no";','yes 42\n'),(halon("a'Q'$x\nb\n"),"a'Q'$x\nb\n")]}
def register(reg):
 for name in tests:
  reg(name,'python',['-B','/tools/nova25a/'+name+'.py'],tests[name],'rosettacode.org/wiki/Category:'+name.capitalize())
