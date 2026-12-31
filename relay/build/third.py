from json import dumps as q
wrap={
 'sml':lambda s:'print '+q(s)+';',
 'aiscript':lambda s:'<: "'+s.replace('\\','\\\\').replace('"','\\"')+'"',
 'nadesiko':lambda s:'『'+s+'』と表示',
 'gorilla':lambda s:'std.out.puts('+q(s)+')',
 'imba':lambda s:'console.log '+q(s[:-1]).replace('{','\\{')+'\n' if s.endswith('\n') else None,
 'rapyd':lambda s:'std.out.puts('+q(s)+')',
 'sibilant':lambda s:'(std.out.puts '+q(s)+')',
}
rows=[
 ('sml','Standard ML','SOSML','sosml.org/',('fun double x = x * 2; print (Int.toString (double 9));','18'),('print ("a" ^ "b");','ab')),
 ('aiscript','AiScript','syuilo AiScript','aiscript-dev.github.io/en/',('let x = 7\n<: x * 6','42'),('<: "hi"','hi')),
 ('nadesiko','Nadesiko','nadesiko3','nadesi.com/',('6*7を表示','42'),('『こんにちは』と表示','こんにちは')),
 ('gorilla','GorillaScript','gorillascript','github.com/ckknight/gorillascript',('print("abc".toUpperCase())','ABC\n'),('print(6 * 7)','42\n')),
 ('imba','Imba','Imba compiler','imba.io/',('console.log 6 * 7','42\n'),('var x = "abc"\nconsole.log x','abc\n')),
 ('rapyd','RapydScript','RapydScript-NG','github.com/kovidgoyal/rapydscript-ng',('def f(x):\n    return x*2\nprint(f(21))','42\n'),('print(sum([1,2,3]))','6\n')),
 ('sibilant','Sibilant','sibilant','github.com/jbr/sibilant',('(print (if true "y" "n"))','y\n'),('(print (length [1 2 3]))','3\n')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,_,url,a,b in rows:reg(n,'qjs',['--std','--script','/tools/'+n+'.js'],[a,b],url)
