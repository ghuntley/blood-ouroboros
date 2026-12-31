from json import dumps
def lf(s):
 assert s.isascii() and s.endswith('\n')
 return s[:-1]
def kindling(s):
 assert '"' not in s
 return 'print("'+lf(s)+'");\n'
def mamal(s):
 v=dumps(lf(s))[1:-1].replace(r'\"',r'\x22').replace("'",r'\x27')
 return "mama bolo('"+v.replace('\\','\\\\')+"')\n"
wrap={'kindling':kindling,'mamal':mamal,'consult':lambda s:'kick off\nsocialise '+dumps(lf(s))+'\nclose the loop\n','cookie':lambda s:'sprinkle('+dumps(lf(s))+');\n','bawal':lambda s:'bawal suru bol '+dumps(s)+'; bawal khatam\n'}
rows=[
 ('kindling','Kindling','@dexravel/kindling',('print(6*7);','42\n'),('print("hi"+"!");','hi!\n'),'print('),
 ('mamal','MamaLang','@ezaz/mamalang',('mama dhori x = 6\nmama bolo(x*7)','42\n'),('mama bolo("hi"+"!")','hi!\n'),'mama bolo("bad'),
 ('consult','ConsultingLang','alangment',('kick off\nsocialise 6 * 7\nclose the loop','42\n'),('kick off\nsocialise "hi"\nclose the loop','hi\n'),'kick off\nsocialise "open'),
 ('cookie','Cookie','cookie-lang',('sprinkle(6*7);','42\n'),('sprinkle("hi"+"!");','hi!\n'),'sprinkle("bad'),
 ('bawal','Bawal Code','@anubhav_codes/bawal-code',('bawal suru ye x = 6; bol x * 7; bawal khatam','42'),('bawal suru bol "hi" + "!"; bawal khatam','hi!'),'bol')]
labels={n:[label,pkg+' / QuickJS'] for n,label,pkg,*_ in rows}
def register(reg):
 for n,_,pkg,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsbg-'+n+'.js'],[a,b],'npmjs.com/package/'+pkg)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
