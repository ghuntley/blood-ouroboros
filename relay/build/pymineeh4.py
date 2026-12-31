from json import dumps
def q(s):
 assert s.endswith('\n')
 return dumps(s[:-1],ensure_ascii=False)
def evillang(s):return 'printLine('+q(s)+');\n'
def haxor(s):return 'print('+q(s)+')\n'
wrap={'evillang':evillang,'haxor':haxor}
labels={'evillang':['Evil Lang','Evil0ctal/Evil-Lang'],'haxor':['Haxor','ao3575911/haxor']}
samples={'evillang':[('func square(x) { return x*x; } printLine(square(6));','36\n'),('var n=7;printLine(n*6);','42\n')],'haxor':[('let n=7\nprint(n * 6)','42\n'),('let x = 5\nx += 1\nprint(x ** 2)','36\n')]}
files={'evillang':'erun','haxor':'hrun'}
def register(reg):
 for id,(label,repo) in labels.items():reg(id,'python',['-B','/tools/pymineeh4/'+files[id]+'.py'],samples[id],'github.com/'+repo)
def facilitation(s):
 assert s.endswith('\n') and '"' not in s
 return 'escreva "'+s[:-1]+'"\n'
def haxorq(s):
 assert '~HxQ~' not in s
 t=q(s.replace('"','~HxQ~'))[1:-1].replace("'",chr(92)+"'")
 return "print('"+t+"'.replace('~HxQ~',chr(34)))\n"
wrap.update(haxor=haxorq,facilitation=facilitation)
labels['facilitation']=['Facilitation','perepepeu/facilitation-lang']
files['facilitation']='frun'
samples['facilitation']=[('escreva 6 * 7','42\n'),('variavel numero x = 12\nescreva x + 3','15\n')]
def haxorc(s):
 assert s.endswith('\n')
 t=s[:-1];tail=''
 for code,n in [(92,4096),(92,256),(92,16),(92,4),(92,1),(34,1),(39,1),(10,1),(13,1)]:
  old=chr(code)*n
  if old not in t:continue
  marker='~Hx'+str(code)+'K'+str(n)+'~'
  assert marker not in t
  t=t.replace(old,marker)
  tail+=".replace('"+marker+"',chr("+str(code)+")*"+str(n)+")"
 return "print('"+t+"'"+tail+")\n"
def fws(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 return 'psh $ '+s+'get 0\n'
wrap.update(haxor=haxorc,fws=fws)
labels['fws']=['FWS','SrFluff/FWS']
files['fws']='fwsrun'
samples['fws']=[('psh ! 6\npsh ! 7\npsh * 0 * 1\nget 2\n','42\n'),('psh $ x\npsh $ y\nswp 0 1\nget 0\n','y\n')]
