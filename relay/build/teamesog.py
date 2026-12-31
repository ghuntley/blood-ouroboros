from functools import lru_cache
import teamjsaj
D='__INSERT_TABLE__'
head='59*1+`o'
class Program(str):pass
def bits(s):return ''.join(b+'o' for b in s)
@lru_cache(maxsize=128)
def emit(c):return bits(teamjsaj.emit(c))
def saturday(s):
 assert s.startswith('.')
 x=Program(head+D.join(map(bits,s[1:].split(D))))
 x.target=s.target
 return x
def lits(item):
 return teamjsaj.lits(item).replace('str(x >> $ & 1)','str(x >> $ & 1, "o")').replace('str(".", map','str("'+head+'", map')
wrap={'saturday':saturday,'lits':lits}
labels={'saturday':['Saturday','WASI C port']}
def register(reg):
 reg('saturday','teamesog',[],[('67*o','42'),(head+'1o0o','.10'),('3(do1s-d[ c ]b)','321'),('23/No','3')],'github.com/cyan-ice/saturday/tree/3e8c394592a69f1acb394009d4ee117c4bf46f16')
