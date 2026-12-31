import teamjsax,teamjsay
from functools import lru_cache
D='__INSERT_TABLE__'
class P(str):pass
def runbits(s,n):
 if n=='phonelogic':return s.translate(str.maketrans({'1':'`1','0':'`0'}))
 return s.translate(str.maketrans({'1':'1~','0':'0~'}))
def wrapbits(s,n):
 a,b=s.split(D)
 assert not set(a+b)-set('01')
 p=P(runbits(a,n)+D+runbits(b,n)+('k' if n=='phonelogic' else ''))
 p.follow=s
 return p
@lru_cache(maxsize=256)
def op(c,n):
 return runbits((teamjsax if n=='phonelogic' else teamjsay).emit(c),n)
def expand(data,n):
 return ''.join(op(c,n) for c in data)
def elo(p):
 return "replaceAll(replaceAll("+teamjsax.elo(p.follow)+",'0','`0'),'1','`1')+'k'"
def vega(p):
 return 'join(split(join(split('+teamjsay.vega(p.follow)+',"0"),"0~"),"1"),"1~")'
wrap={'phonelogic':lambda s:wrapbits(s,'phonelogic'),'irctrench':lambda s:wrapbits(s,'irctrench'),'elo':elo,'vega':vega}
labels={'irctrench':['IRC trench','WASI C port'],'phonelogic':['1-866-025-4037','WASI C port']}
def register(reg):
 for name,port,slug,tests in [('irctrench','trench','irc_trench',[('@`,^!^!~\n 1','1'),('1@!,^^!~~','11')]),('phonelogic','phone','one_866_025_4037',[('``k01','1'),('```rk10','10')])]:
  reg(name,'teamesoa'+port,[],tests,'github.com/bangyen/esolangs/tree/3ad535f26f053627e2a35ab407e70f39640729d4/src/esolangs/languages/'+slug)
