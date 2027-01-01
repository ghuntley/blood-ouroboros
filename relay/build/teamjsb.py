from json import dumps as q
def lf(s):
 assert s.endswith('\n')
 return s[:-1]
def fmt(s):
 return q(s).replace('{','\\{').replace('}','\\}')
def bamboo(s):
 assert '"' not in s and s.endswith(chr(10))
 return ''.join('say "'+line+'"'+chr(10) for line in s.splitlines())
def inkle(s):
 t=''.join(('\\'+c if c in '{}#|' else c) for c in q(lf(s)))
 for a,b in (('->','-\\>'),('<-','<\\-'),('<>','<\\>'),('//','/\\/'),('/*','/\\*')):
  t=t.replace(a,b)
 return '{'+t+'}\n'
def lsl(s):
 # llSay caps a chat message at 1024 UTF-8 bytes. JSON-escape the input,
 # then split inside the actual LSL program instead of rescanning all bytes.
 if not s.isascii():raise ValueError('LSL requires ASCII in this chain')
 return 'emit(string s){integer n=llStringLength(s);if(n<=900){llSay(0,s);return;}integer h=n/2;emit(llGetSubString(s,0,h-1));emit(llGetSubString(s,h,-1));}default{state_entry(){emit('+q(s)+');}}'
wrap={
 'bamboo':bamboo,'inkle':inkle,'lsl':lsl,
 'tide':lambda s:'print('+fmt(s)+')',
 'beez':lambda s:'print('+fmt(lf(s))+')\n',
 'insitux':lambda s:'(print '+q(lf(s),ensure_ascii=False)+')\n',
 'groq':lambda s:q(s)+' + ""',
 'fscript':lambda s:'let txt = '+q(s)+'\ntxt',
 'wenyan':lambda s:'吾有一言。曰「「'+s.replace('\\','\\\\')+'」」。書之。' + chr(10),
 'ahadu':lambda s:'ጻፍ('+q(lf(s),ensure_ascii=False)+')\n',
}
rows=[
 ('bamboo','Bamboo','@pandaqi/pq-bamboo','Pandaqi/pq-bamboo',('say 6 times 7','42\n'),('say "A" plus "B"','AB\n')),
 ('inkle','ink (inkle)','inkjs','y-lohse/inkjs',('Hello {6*7}','Hello 42\n'),('VAR x = 4\n{x+x}','8\n')),
 ('lsl','Linden Scripting Language','@rezless/vm','i-doll/rezless',('default{state_entry(){llSay(0,(string)(6*7));}}','42'),('default{state_entry(){llSay(0,"a");llSay(0,"b");}}','ab')),
 ('tide','Tide','@tidelang/tide','tidelang/tide',('print(6*7)','42'),('print("a" + "b")','ab')),
 ('beez','Beez','@beez-lang/compiler','AhzamyCode/beez-lang',('print("hi")','hi\n'),('print(6*7)','42\n')),
 ('insitux','Insitux','insitux','phunanon/Insitux',('(print (* 6 7))','42\n'),('(print "x" "y")','xy\n')),
 ('groq','GROQ','groq-js','sanity-io/groq-js',('6*7','42'),('"a" + "b"','ab')),
 ('fscript','FScript','@magnusopera/fscript','FScriptLang/FScript',('let x = 7\nx * 6','42'),('"hello"','hello')),
 ('wenyan','Wenyan','@wenyan/core','LingDong-/wenyan-lang',('吾有一數。曰三。書之。' + chr(10),'3'),('吾有一言。曰「「hi」」。書之。','hi')),
 ('ahadu','Ahadu','@halemneh/ahadu','halemneh/ahadu-2',('ጻፍ("hi")','hi\n'),('ጻፍ(ደምር([1፣ 2፣ 3]))','6\n')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,_,url,a,b in rows:
    reg(n,'qjs',['--std','--script','/tools/teamjsb-'+n+'.js'],[a,b],'github.com/'+url)
