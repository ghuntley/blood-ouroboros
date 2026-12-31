from json import dumps
def q(s):return dumps(s,ensure_ascii=False)
def lf(s):
 assert s.endswith('\n')
 return s[:-1]
def pack(s,lang):
 # X-delimited hexadecimal data cannot contain these run markers.
 # Encode consecutive backslashes in one scan. Repeated substring
 # searches for 65,536 backslashes can be quadratic on older Python.
 import re
 sizes=(65536,16384,4096,1024,256,64,16,4)
 first=len(sizes)
 assert not any('~'+chr(97+i) in s for i in range(len(sizes)))
 def encode_run(match):
  nonlocal first
  n=match.end()-match.start()
  parts=[]
  for i,k in enumerate(sizes):
   count,n=divmod(n,k)
   if count:
    first=min(first,i)
    parts.append(('~'+chr(97+i))*count)
   if n<4:break
  return ''.join(parts)+chr(92)*n
 s=re.sub(r'\\{4,}',encode_run,s)
 pairs=[('~'+chr(97+i),4*('~'+chr(98+i) if k>4 else chr(92)))
        for i,k in enumerate(sizes) if i>=first]
 def literal(t):
  if lang=='hispano':return "'"+t.replace("'","' + \"'\" + '")+"'"
  if lang=='loreline':return q(t).replace('$','\\$').replace('<','\\<').replace('>','\\>')
  return q(t)
 x=literal(s)
 if lang=='hispano':x='('+x+')'
 for key,value in pairs:
  args=literal(key)+','+literal(value)+')'
  if lang=='bhojpuri':x='jagah('+x+','+args
  else:x+='.'+{'kop':'Replace','loreline':'replace','hispano':'reemplazar'}[lang]+'('+args
 return x
wrap={
 'bhojpuri':lambda s:'ka ho bhaiya\nbol ho '+pack(lf(s),'bhojpuri')+';\nchalat bani bhaiya\n',
 'kop':lambda s:'print('+pack(lf(s),'kop')+');\n',
 'hispano':lambda s:'mostrar '+pack(lf(s),'hispano')+'\n',
 'loreline':lambda s:'beat Start\n  "$'+'{'+pack(s,'loreline')+'}"\n',
 'lazarus':lambda s:'vox('+q(lf(s))+')\n',
 'lumos':lambda s:'print('+q(lf(s))+')\n',
 'noob':lambda s:'chat('+q(lf(s))+');\n',
 'wabun':lambda s:'「'+lf(s)+'」を書きけり。\n',
 'liyad':lambda s:'($concat '+q(s)+' "")\n',
}
rows=[
 ('bhojpuri','Bhojpuri Lang','@aayazk/bhojpuri-lang','github.com/aayazkhan/bhojpuri-lang',('ka ho bhaiya\nbol ho 6*7;\nchalat bani bhaiya','42\n'),('ka ho bhaiya\nbol ho "hi";\nchalat bani bhaiya','hi\n'),'ka ho bhaiya\nbol ho (;\nchalat bani bhaiya'),
 ('hispano','Hispano','hispano-lang','github.com/nicvazquezdev/hispano-lang',('mostrar 6 * 7','42\n'),('mostrar "hello"','hello\n'),'mostrar ('),
 ('lazarus','Lazarus','lazarus-lang','github.com/lazarus-language/lazarus',('vox(6 * 7)','42\n'),('vox("hi")','hi\n'),'vox('),
 ('lumos','Lumos','lumos-language','github.com/Uchida16104/Lumos-Language',('print(6 * 7)','42\n'),('print("hello")','hello\n'),'print('),
 ('noob','NoobScript','noobscript-lang','github.com/HuNTer8272/noobscript-lang',('chat(6*7);','42\n'),('chat("hi");','hi\n'),'chat(;'),
 ('wabun','Wabun','wabun-lang','github.com/RTCK-reina/wabun-lang',('三を 値 と云ふ。 値 を書きけり。','3\n'),('「世界」を書きけり。','世界\n'),'（を書きけり。'),
 ('kop','KopScript','kopscript','github.com/TheKoppinator/kopscript',('print(6*7);','42\n'),('print("hello");','hello\n'),'print(;'),
 ('liyad','Liyad','liyad','github.com/shellyln/liyad',('(* 6 7)','42'),('($if true "x" "y")','x'),'('),
 ('loreline','Loreline','loreline','github.com/jeremyfa/loreline',('beat Start\n  "$'+'{6*7}"\n','42'),('beat Start\n  if true\n    good\n  else\n    bad\n','good'),'beat Start\n  (\n'),
]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsj-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
