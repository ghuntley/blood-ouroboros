import json
wrap={
 '1-1':lambda s:'1|@'+s+'\n2|@||3|3\n3|halt',
 '0587':lambda s:'04('+s+')',
 'bip':lambda s:'say '+json.dumps(s)+' without a new line',
 'sed':lambda s:'s@^@'+s[:-1]+'@\n' if s.endswith('\n') and not set('&$@\\\n').intersection(s[:-1]) else None,
}
rows=[
 ('1-1','1.1','1.1',('1|aaba\n2|a|b|2|3\n3|halt','bbbb'),('1|sky\n2|sea|old|4|3\n3|sky|air|4|4\n4|halt','air')),
 ('0587','0587','0587',('0406(41)','42'),('04(yes(no))','yes(no)')),
 ('jumplang','Jumplang','Jumplang',('^'*33+'-.','A'),('^'*34+'v.++.','BD')),
 ('qarkegs','DJ Qarkegs - Above The Sky','DJ_Qarkegs_-_Above_The_Sky',('0'+'4'*65+'3141','AB'),('0'+'4'*67+'0'+'4'*68+'511','CD')),
]
labels={n:[name,'Hakerh400 / QuickJS'] for n,name,*_ in rows}
labels['qarkegs'][1]='Qarkegs / C'
labels.update(sed=['sed','rwtodd Go.Sed'],bip=['Baba Is Program','Ouroboros statement subset'])
def register(reg):
 reg('ed','qjs',['--std','--script','/tools/ed.js'],[('a\nx\ny\n.\n1d\n1p\nQ\n','y\n'),('a\na\n.\ni\nb\n.\n1,$p\nQ\n','b\na\n')],'pubs.opengroup.org/onlinepubs/9799919799/utilities/ed.html')
 reg('m4','qjs',['--std','--script','/tools/m4.js'],[("incr(41)",'42'),("changequote([,])define([f],[$1-$1])f(ab)",'ab-ab')],'www.gnu.org/software/m4/')
 for n,_,url,a,b in rows:
  if n=='qarkegs':
   reg(n,'qarkfast',[],[a,b],'esolangs.org/wiki/'+url)
   continue
  reg(n,'qjs',['--std','--script','/tools/'+n+'.js'],[a,b],'esolangs.org/wiki/'+url)
 reg('sed','sed',[],[('s/^$/abc/\ny/abc/xyz/\n','xyz\n'),('s/^$/hi/\np\n','hi\nhi\n')],'github.com/rwtodd/Go.Sed')
 reg('bip','qjs',['--std','--script','/tools/bip.js'],[('x is 20 say x plus 22','42\n'),('say "a" without a new line say "B"','aB\n')],'esolangs.org/wiki/Baba_is_program')
wrap.update(ed=lambda s:'a\n'+s+'.\n1,$p\nQ\n' if s.endswith('\n') else None,
 m4=lambda s:'changequote([!,!])define([!emit!],[![!'+s+'!]!])emit()')
labels.update(ed=['ed','Ouroboros buffer commands'],m4=['M4','Ouroboros macro subset'])
