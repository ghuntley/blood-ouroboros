def sass(s):
 assert s.endswith('\n')
 def quote(t):
  return t.replace('\\',r'\5C ').replace('"',r'\22 ').replace('#',r'\23 ').replace('\t',r'\9 ').replace('\r',r'\D ')
 return ''.join('@debug "'+quote(t)+'"\n' for t in s[:-1].split('\n'))
wrap={'sass':sass}
labels={'sass':['Sass','sass.js 0.11.1 / LibSass 3.6.2 via QuickJS']}
def register(reg):
 reg('sass','qjs',['--std','--script','/tools/rmsassjs/main.js'],[
  ('$x: 6\n@debug $x * 7\n','42\n'),
  ('@for $i from 1 through 3\n  @debug $i * $i\n','1\n4\n9\n'),
  (sass('Hi "x" \\ #{hello}\nnext\n'),'Hi "x" \\ #{hello}\nnext\n')
 ],'registry.npmjs.org/sass.js/0.11.1')
