from json import dumps
def lf(s):
 assert s.isascii() and s.endswith('\n')
 return s[:-1]
def zaptmpl(s):
 value=dumps(lf(s))[1:-1].replace(r'\"',r'\x22').replace("'",r'\x27').replace('`',r'\x60').replace('{',r'\x7b').replace('~>',r'\x7e>')
 return 'print(`'+value+'`)\n'
def pray(s):
 assert not set("'"+'"').intersection(s)
 return "Hail Mary, who had forgiven as one would have said ,"+lf(s)+"', And talked as one would have had forgiven. Amen.\n"
def shash(s):
 assert '"' not in s and '~>' not in s
 return 'pf("'+lf(s)+'")\n'
def hplus(s):
 return 'bolo("'+lf(s).replace('"',""" " + '"' + " """.strip())+'");\n'
wrap={'shash':shash,'pray':pray,'hplus':hplus}
rows=[
 ('shash','ShashX','shashx',('pf(6*7)','42\n'),('pf("hi")','hi\n'),'pf('),
 ('hplus','H++ (Ansh)','h-plus-plus-ansh',('bolo(6*7);','42\n'),('bolo("hi"+"!");','hi!\n'),'bolo(;'),
 ('pray','PrayThisWorks','praythisworks',("Hail A, who x as one would have said ,6', And who y as one would have said ,7', And who z as one would have thought as one would have x and y, And talked as one would have z. Amen.",'13\n'),(pray('hi\n'),'hi\n'),'Hail Mary, will missing have x peacefully. Amen.')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsbk-'+n+'.js'],[a,b],'npmjs.com/package/'+pkg)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
