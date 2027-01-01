from json import dumps
def q(s):return dumps(s,ensure_ascii=False)
def fmt(s):return q(s).replace('{','\\{').replace('}','\\}')
def lf(s):
 assert s.endswith('\n')
 return s[:-1]
def raw(s):
 assert '"' not in s
 return '"'+s+'"'
def artemis(s):
 assert '\\' not in s
 return ''.join('(println '+raw(l)+')\n' for l in lf(s).split('\n'))
wrap={
 'artemis':artemis,
 'kin':lambda s:''.join('tangaza_amakuru('+raw(l)+')\n' for l in lf(s).split('\n')),
 'owlet':lambda s:'(print '+raw(lf(s))+')\n',
 'pounce':lambda s:raw(s)+' dup drop\n',
 'faby':lambda s:'flow main\n  print('+fmt(s)+')\n',
 'kodi':lambda s:'print('+q(s)+')\n',
 'cuneicode':lambda s:'inscribe '+q(s)+'\n',
 'breeze':lambda s:'show '+fmt(s)+'\n',
 'prism':lambda s:'const x = '+q(s).replace('${','\\${')+'; x\n',
 'sharif':lambda s:'SHOW '+q(s)+'\n',
}
rows=[
 ('artemis','Artemis','@artemis-lang/interpreter','npmjs.com/package/@artemis-lang/interpreter',('(println (* 6 7))','42\n'),('(println (+ 1 2))','3\n'),'(println ('),
 ('kin','Kin','@kin-lang/kin','github.com/kin-lang/kin',('tangaza_amakuru(6*7)','42\n'),('tangaza_amakuru(1+2)','3\n'),'tangaza_amakuru(;'),
 ('owlet','Owlet','owlet','github.com/nirvanasupermind/owlet',('(print (* 6 7))','42\n'),('(print (+ 1 2))','3\n'),'(print ('),
 ('pounce','Pounce','@pounce-lang/core','github.com/pounce-lang/core',('17 dup +','34'),('6 7 *','42'),'"unfinished'),
 ('faby','Faby','@fabycode/cli','npmjs.com/package/@fabycode/cli',('flow main\n  print(6*7)','42'),('flow main\n  print(1+2)','3'),'flow main\n  print('),
 ('kodi','KodiScript','@issadicko/kodi-script','github.com/issadicko/kodi-script-ts',('print(6*7)','42'),('print(1+2)','3'),'print(;'),
 ('cuneicode','Cuneicode','cuneicode','github.com/sinchancybersecurity/cuneicode',('inscribe 6*7','42'),('inscribe 0.1 + 0.2 == 0.3','true'),'inscribe ('),
 ('breeze','Breeze','breeze-lang','npmjs.com/package/breeze-lang',('show 6*7','42'),('show 1 + 2','3'),'show ('),
 ('prism','Prism','@prism-lang/core','github.com/HaruHunab1320/Prism-TS',('6*7','42'),('const x = 5; x*2','10'),'const x='),
 ('sharif','Sharif NOVA','nova-lang','github.com/Sharifwa123/nova-lang',('SHOW 6*7','42'),('SHOW 1 + 2','3'),'SHOW ('),
]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsf-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
