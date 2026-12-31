def groovy(s):
 assert s.endswith('\n') and len(s)>1
 def lit(x):
  return "'"+x.replace('\\','\\\\').replace("'","\\'").replace('\n','\\n').replace('\r','\\r').replace('\t','\\t')+"'"
 return 'def emit = { a, b -> println a + b }; emit('+lit(s[0])+','+lit(s[1:-1])+')\n'
wrap={'groovy':groovy}
labels={'groovy':['Groovy','Original scalar Groovy interpreter on CPython WASI']}
def register(reg):
 reg('groovy','python',['-B','/tools/pylane10g/run.py'],[
  ('def n = 6; def seven = { it * 7 }; println seven(n)\n','42\n'),
  ("def base = 5; def combine = { x, y -> base + x * y }; println combine(2,3)\n",'11\n'),
  ("def repeat = { n -> 'ab' * n }; print repeat(2); println '!'\n",'abab!\n'),
  (groovy("A'b\\C\nD\n"),"A'b\\C\nD\n")],'docs.groovy-lang.org/latest/html/documentation/core-closures.html')
