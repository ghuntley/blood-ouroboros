from json import dumps
def lf(s):
 assert s.endswith('\n')
 return s[:-1]
def q(s):return dumps(lf(s),ensure_ascii=False)
def fmt(s):return q(s).replace('{','\\{').replace('}','\\}')
def snobol4(s):
 return ''.join('        OUTPUT = "'+line.replace('"','" \'"\' "')+'"\n' for line in lf(s).split('\n'))+'END\n'
def rapira(s):
 return ''.join('ВЫВОД: "'+line.replace('"','""')+'";\n' for line in lf(s).split('\n'))
def trac(s):
 depth=0
 for c in s:
  if c=='(':depth+=1
  if c==')':depth-=1
  assert depth>=0
 assert depth==0
 return '#(ps,('+s+'))#(hl)\n'
def conso(s):
 return 'start conso\nconso print "'+lf(s).replace('"','"+\'"\'+"')+'";\nend conso\n'
wrap={
 'snobol4':snobol4,
 'rapira':rapira,
 'trac':trac,
 'conso':conso,
 'sago':lambda s:'say('+fmt(s)+')\n',
 'arc':lambda s:'print('+fmt(s)+')\n',
 'akari':lambda s:'say('+q(s)+')\n',
 'bangla':lambda s:'print_koro('+q(s)+');\n',
 'jsn':lambda s:'[{"print":'+q(s)+'}]\n',
 'deva':lambda s:'दर्शय('+q(s)+')\n',
}
rows=[
 ('snobol4','SNOBOL4','snobol','npmjs.com/package/snobol',('        OUTPUT = 6 * 7\nEND\n','42\n'),('       X = 8\n       OUTPUT = X + 3\nEND\n','11\n'),'       OUTPUT = (\nEND\n'),
 ('rapira','Rapira','rapira','github.com/begoon/rapira',('ВЫВОД: 6 * 7;','42\n'),('ВЫВОД: "а"+"б";','аб\n'),'ВЫВОД: (;'),
 ('trac','TRAC','trac64i','github.com/begoon/trac',('#(ps,#(ml,6,7))#(hl)','42'),('#(ps,#(ad,1,2))#(hl)','3'),None),
 ('sago','Sago','sago-lang','npmjs.com/package/sago-lang',('say(6 * 7)','42\n'),('say("ab" + "cd")','abcd\n'),'say('),
 ('arc','Arc (kai-builds-ai)','arc-lang','github.com/kai-builds-ai/arc-lang',('print(6 * 7)','42\n'),('print((1 + 2) * 2)','6\n'),'print('),
 ('akari','Akari','akari-lang','codeberg.org/HvK_Okla/Akari',('say(6 * 7)','42\n'),('say("ab" + "cd")','abcd\n'),'say('),
 ('bangla','BanglaScript','banglascript-lang','npmjs.com/package/banglascript-lang',('print_koro(6*7);','42\n'),('print_koro((1+2)*2);','6\n'),'print_koro(;'),
 ('conso','Conso','@converso-empire/conso','github.com/Converso-Empire/conso',('start conso\n conso print 6 * 7;\nend conso','42\n'),('start conso\n conso print "a"+"b";\nend conso','ab\n'),'start conso\nconso print ;\nend conso'),
 ('jsn','JSN','@jsonists/jsn','github.com/jsonists/jsn',('[{"print":{"mul":[6,7]}}]','42\n'),('[{"let":{"n":{"add":[2,3]}}},{"print":"val={n}"}]','val=5\n'),'[{"print":]'),
 ('deva','Devabhāṣā','devabhasha','github.com/pariharshyamu/devabhasha',('दर्शय(6*7)','42\n'),('दर्शय("ab"+"cd")','abcd\n'),'दर्शय('),
]
labels={n:[label,engine] for n,label,engine,*_ in rows}
def register(reg):
 for n,_,_,url,a,b,_ in rows:reg(n,'qjs',['--std','--script','/tools/teamjsg-'+n+'.js'],[a,b],url)
if __name__=='__main__':
 from test import command
 import subprocess as sp
 for n,*_,src in rows:
  if src is None:continue
  p=sp.run(command(n),input=src.encode(),capture_output=True,timeout=10)
  assert p.returncode!=0 and not p.stdout and p.stderr,n
  print('PASS malformed',n)
