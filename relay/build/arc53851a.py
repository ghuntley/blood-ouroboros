import json,re
q=json.dumps
def pvs(s):return 'print('+'+newline+'.join(q(x) for x in s.split('\n'))+')'
def para(s):
 return ''.join('printf("%c",'+str(ord(x))+');' if j%2 else 'printf("%s",'+q(x)+');' for j,x in enumerate(re.split("([*$'])",s)) if x)
def bal(s):
 assert s and not set('*$\n').intersection(s)
 return 'FORMAT F (*'+s+'*)$ WRITE ($$ F)$ FINISH$'
def ideal(data,body):
 return 'IDEAL\nP386\nMODEL FLAT, C\nDATASEG\n'+data+'\nCODESEG\nEXTRN printf:PROC\nEXTRN putchar:PROC\nPROC main\n'+body+'\nmov eax,0\nret\nENDP main\nEND main\n'
def asm(s):
 assert "'" not in s and "\n" not in s
 return ideal("fmt db '%s',0\nmsg db '"+s+"',0",'push offset msg\npush offset fmt\ncall printf\nadd esp,8')
def say(s):return json.dumps([['always',['say',s,'once']]],separators=(',',':'))
wrap={'kodu51':say,'ideal51':asm,'balgol51':bal,'parasol51':para,'pvs51':pvs}
defs={
 'kodu51':('Kodu','Visual score and speech rules','www.kodugamelab.com/resources/kodu_says_yuck'),
 'ideal51':('TASM','Borland IDEAL mode flat 32-bit assembly','www.bitsavers.org/pdf/borland/turbo_assembler/Turbo_Assembler_Version_5_Quick_Reference.pdf'),
 'balgol51':('BALGOL','Integer assignment and formatted output','datatron.blogspot.com/2018/08/balgol-burroughs-algebraic-compiler.html'),
 'parasol51':('Parasol','Typed declarations, arithmetic and printf','github.com/bobjervis/parasol/blob/02fe4d983ca01608b6f2c040b0c29a004f66eee4/test/src/csv_test.p'),
 'pvs51':('PVS','PVSio executable expressions and output','github.com/SRI-CSL/PVS/blob/471f0ae15b3c0eaa5651dcc15b6c41e8415c2b97/lib/pvsio_prelude.pvs')}
labels={n:[name,desc+' subset / CPython WASI'] for n,(name,desc,_) in defs.items()}
def score(actions,amount):
 return q([['always',[op,'red',n,'once']] for op,n in actions]+[[['scored','red',amount],['say','ok','once']]])
def put(body):return ideal("unused db 'x',0",body+'\npush eax\ncall putchar\nadd esp,4')
tests={
 'kodu51':[(score([('score',2),('score',3)],5),'ok'),(score([('set score',9),('subtract',4)],6),''),(score([('set score',3),('score',1)],4),'ok')],
 'ideal51':[(put('mov eax,65\ninc eax'),'B'),(put('mov eax,10\nimul eax,7\nsub eax,1'),'E'),(ideal("fmt db '%d',0",'mov ebx,40\nadd ebx,2\npush ebx\npush offset fmt\ncall printf\nadd esp,8'),'42')],
 'balgol51':[('INTEGER N$ OUTPUT O (N)$ FORMAT F (I3)$ N=7*6$ WRITE($$ O,F)$ FINISH$',' 42'),('FORMAT F (*AB*,B2,*C*)$ WRITE($$ F)$ FINISH$','AB  C'),('INTEGER X$ FORMAT P (*X=*,I1)$ OUTPUT A (X)$ X=2+3*2$ WRITE($$ A,P)$ FINISH$','X=8')],
 'parasol51':[('int x = 10; x = x*4+2; printf("%d", x);','42'),('string s = "hey";printf("%d",s.length());','3'),('printf("%c:%s",65,"OK");','A:OK')],
 'pvs51':[('LET x = 2+3*4 IN print(x)','14'),('print(upcase("a") + space + downcase("B"))','A b'),('println(strfind("c","abcdef"))','2\n')]}
bad={'kodu51':'[["always",["missing","once"]]]','ideal51':put('mov eax,missing'),'balgol51':'WRITE($$ F)$ FINISH$','parasol51':'printf("%s",missing);','pvs51':'print(missing)'}
def register(reg):
 for n,(_,_,r) in defs.items():
  x='Ab+9!? "X"'
  reg(n,'python',['-B','/tools/arc53851a/main.py',n],tests[n]+[(wrap[n](x),x)],r)
