from json import dumps
def lf(s):
 assert s.isascii() and s.endswith('\n')
 return s[:-1]
def single(s):
 x=dumps(lf(s))[1:-1].replace(chr(92)+'"',chr(92)+'u0022').replace("'","\\u0027").replace(chr(92),chr(92)*2)
 return "'"+x+"'"
def glangg(s):
 assert '"' not in s
 return 'show "'+lf(s)+'"\n'
wrap={'gonu':lambda s:'print '+dumps(lf(s))+'\n','glangg':glangg,'minang':lambda s:'cetak '+single(s)+'\n','codescr':lambda s:'say('+single(s)+')\n'}
rows=[
 ('gonu','Gonu','gonulang',('fun twice(x) {\nreturn x*2\n}\nprint twice(21)\n','42\n'),('print "hi" + "!"\n','hi!\n'),'print "bad'),
 ('glangg','G Language','@gandib/g',('func hello\nshow "Hello"\nend\ncall hello\n','Hello\n'),('show "hi" + "!"\n','hi!\n'),'show "bad'),
 ('minang','MinangScript','minangscript',('buek x = 6\ncetak x * 7\n','42\n'),('cetak "hi" + "!"\n','hi!\n'),'cetak "bad\n'),
 ('codescr','CodeScript','@jishaanyazmi/code-script',('make x = 6\nsay(x * 7)\n','42\n'),('say("hi" + "!")\n','hi!\n'),'say("bad\n')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsbb-'+n+'.js'],[a,b],'npmjs.com/package/'+pkg)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
