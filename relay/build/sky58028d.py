D='__INSERT_TABLE__'
A='0123456789abcdefX'
class Program(str):pass
def delta(n):return '+'*n+'-'*(-n)
def emit(c):return delta(ord(c)-56)+'.'+delta(56-ord(c))
def table(s):return s.translate({ord(c):emit(c) for c in set(s)})
def make(s):
 assert s.isascii()
 y=Program('#'+delta(56)+D.join(table(t) for t in s.split(D))+'$\n')
 y.raw=s
 return y
def bhram(y):
 import sun56017a
 body,pairs=sun56017a.compress(y.raw,emit)
 x='"'+body+'"'
 prefix=''
 for i,(a,b) in enumerate(pairs):
  if i and i%20==0:prefix+='var x'+str(i)+' = '+x+';';x='x'+str(i)
  x='replace('+x+',"'+a+'","'+b+'")'
 return prefix+'display("#'+delta(56)+'" + '+x+' + "$")\n'
labels={'giaps28':['Γιάαααααααααααααααααααααααααααα','PSTF unbounded accumulator, condition, test and Unicode / C WASI']}
bad={'giaps28':'#*.$'}
wrap={'giaps28':make}
def register(reg):
 reg('giaps28','sky58028d',[],[('#'+'+'*61+'.+++++++++++.$','=H'),('#++?++.$','\x03'),('#>++.$','\x01'),('#-?++.$','\x02')],'esolangs.org/w/index.php?title=%CE%93%CE%B9%CE%AC%CE%B1%CE%B1%CE%B1%CE%B1%CE%B1%CE%B1%CE%B1%CE%B1%CE%B1%CE%B1%CE%B1%CE%B1%CE%B1%CE%B1%CE%B1%CE%B1%CE%B1%CE%B1%CE%B1%CE%B1%CE%B1%CE%B1%CE%B1%CE%B1%CE%B1%CE%B1%CE%B1%CE%B1&oldid=164615')
