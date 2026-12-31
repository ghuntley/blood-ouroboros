from orbit11c import brasca as old
D='__INSERT_TABLE__'
def table(d):
 return d.translate({i:str(i)+' . ' for i in range(128)})
class Generated(str):pass
def qrpn(s):
 assert s.isascii()
 p=Generated(D.join(map(table,s.split(D))))
 p.raw=s
 return p
def brasca(s):
 if not isinstance(s,Generated):return old(s)
 p=old(s.raw)
 assert p.endswith('0,[o]\n')
 return p[:-6]+"0,[n` . `ooo]\n"
wrap={'qrpn':qrpn}
labels={'qrpn':['Qwerty Reverse Polish Notation','Integer RPN arithmetic and bindings / C WASI']}
def register(reg):
 reg('qrpn','spr52015c',[],[('7 6 * #','42'),('65 ) .','B'),('35 =k $k $k + .','F')],'esolangs.org/w/index.php?title=Qwerty_Reverse_Polish_Notation&oldid=53118')
