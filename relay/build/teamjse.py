from json import dumps
def q(s):return dumps(s,ensure_ascii=False)
def lf(s):
 assert s.endswith('\n')
 return s[:-1]
def uguisu(s):
 assert '"' not in s and '\\' not in s
 return 'fn main(){console.write("'+s+'");}\n'
wrap={
 'uguisu':uguisu,
 'yaazhi':lambda s:'அச்சிடு('+q(lf(s))+');\n',
 'wang':lambda s:'let x = '+q(s)+'; x\n',
 'jist':lambda s:'mark('+q(lf(s))+');\n',
 'naide':lambda s:'log '+q(lf(s))+'\n',
 'tova':lambda s:'print('+q(lf(s)).replace('{',chr(92)+'{')+')\n',
}
rows=[
 ('uguisu','Uguisu','uguisu-js','github.com/uguisu-dev/uguisu',('fn main(){console.writeNum(6 * 7);}','42'),('fn main(){console.write("ok");}','ok')),
 ('yaazhi','YaazhiCode','yaazhicode','github.com/sugenthar/yaazhiCode',('அச்சிடு($௬ * $௭);','42\n'),('அச்சிடு($௨ + $௩);','5\n')),
 ('wang','Wang','wang-lang','github.com/artpar/wang',('6*7','42'),('let x = "hi"; x','hi')),
 ('jist','JistScript','jistscript','github.com/JistScript/Base',('mark(6*7);','42\n'),('mark((3+2)*4);','20\n')),
 ('naide','NAIDE','naider','github.com/irxk/naide',('log 6*7','42\n'),('log "hello"','hello\n')),
 ('tova','Tova','tova','github.com/tova-lang/tova-lang',('print(6 * 7)','42\n'),('fn f(x){ x*2 }\nprint(f(3))','6\n')),
]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b in rows:reg(n,'qjs',['--std','--script','/tools/teamjse-'+n+'.js'],[a,b],url)
