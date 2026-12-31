from functools import lru_cache
import teamjsav,json
D='__INSERT_TABLE__'
class Program(str):pass
head='+'*32+').'+ '+'*48+')'
def code(s):
 assert s[1::2]==' '*(len(s)//2)
 return s[::2].replace('0','(@,(@.').replace('1','(+@,(@.')
@lru_cache(maxsize=128)
def emit(c):return code(teamjsav.emit(c))
def envy(s):
 x=Program(head+D.join(map(code,s.split(D))))
 x.target=s.target
 return x
def wisp(p):
 return r'(let [x (.join (Array.from '+json.dumps(p.target)+r' (fn [c] (.replaceAll (.replaceAll (.join (.reverse (.split (.padStart (.toString (.charCodeAt c 0) 2) 8 "0") "")) "") "0" "\u0028@,\u0028@.") "1" "\u0028+@,\u0028@."))) "")] (+ "'+head.replace(')',r'\u0029')+'" x))'
wrap={'envy':envy,'wisp':wisp}
labels={'envy':['ENVY','WASI C port']}
def register(reg):
 reg('envy','teamesom',[],[(head+code('0 1 '),'0 1 '), ('+++{@-}','\x03\x02\x01'),('++).+++),(@.(@','\x02\x03')],'github.com/las-r/envy/tree/ecc82b2ffadc066579a6e82ede37d92a644369c2')
