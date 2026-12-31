import json,re
D='__INSERT_TABLE__'
def seq(s):
 assert s.isascii() and s.count(D)==1
 return '00='+D.join(v.encode().hex() for v in s.split(D))
def gregor(s):return '^1_#'+s
def witt(s):
 assert '@' not in s and '}' not in s and ':=' not in s
 return 'Result:='+s+'}'
def omega(s):
 assert '"' not in s and '\n' not in s
 return '"'+s.replace('~','~~')+'"~OZ'
def bulgu(s):
 assert '|' not in s
 return ':|}}}]~|*.]~{{%<>}}=|'+s+'|'
def main(body):return '=main:([str]arr args)\n'+body+'\n0\nnum\n'
def pol(s):return main('; (,'+json.dumps(s)+')print')
def lem(s):
 assert s.endswith('\n')
 # Let the host encode the whole uninterrupted run of hex digits.
 # Locate the longest run containing the table placeholder.
 a,b=s[:-1].split(D)
 j=len(a.rstrip('0123456789abcdef'));k=len(b)-len(b.lstrip('0123456789abcdef'))
 x=bytes.fromhex(a[j:]).decode('ascii')+D+bytes.fromhex(b[:k]).decode('ascii')
 return 'ImpLib text\n[io.console].Println '+json.dumps(a[:j])+'+[text].Hex('+json.dumps(x)+')+'+json.dumps(b[k:])+'\n'
wrap={fn.__name__+'spr47':fn for fn in (lem,pol,bulgu,omega,witt,gregor,seq)}
def table(d,n):return d if n=='lemspr47' else d.encode().hex()
items=[
 ('Lemick','lemick.sourceforge.net/papers/refman.pdf','typed loop and console',[('Dim i As Integer\nFor i = 1 To 3\n[io.console].Println i*2\nNext','2\n4\n6\n'),('Dim n As Integer\nn = 40+2\n[io.console].Println n','42\n'),('ImpLib text\n[io.console].Println [text].Repeat("xy",3)+[text].Hex("az")','xyxyxy617a\n')],'Dim n As Integer\nn = "abc"'),
 ('PolishScript',156885,'main, prefix operations and call forms',[(main('; (, * 6 7)print'),'42'),(main('; =a 3 ; (, +a *a 4)print'),'15'),(main('; (,(,10)arrtostr)print'),'10')],main('; (,bad)print')),
 ('Bulgu',108900,'live tape, delimiter search and relative transfer',[('++.','-'),(':|}}]+++. |A','D'),(bulgu('abc'),'abc'),(':|}}]~*]_.|AC','\x02')],':'),
 ('Omegaplex',175450,'linear string mode and stack arithmetic',[('\"hi\"\"!\"~OZ','hi!'),('67*oZ','42'),('5y+oZ','10'),('"abc"OZ','cba'),(omega('abc'),'abc')],'oZ'),
 ('Wittgen',62028,'assign and retrieve with Result query',[('a:=hi}Result:=@a}@a}!}','hihi!'),('Result:=old}Result:=@missing}}','old'),('a:=key}key:=OK}Result:=@@a}}}','OK')],'Result:=unclosed'),
 ('Gregorovich',120287,'exponent, registers and output',[('^2_#4+4','32'),('^1_Rega,6_#a*7','42'),('^1_#Hello,world!','Hello,world!')],'^1_Y'),
 ('SequenceScript',68186,'hex cells, jumps and big-endian cell 00 projection',[('00=3E\n01=00\n02=00\n00+01\n01+01\n01=03:07\n02=00:03','A'),('00=32\n01=3C\n00+[01]','n'),('00=43\n00-01\n00=42:04\n00=44','B'),('00=41\n01=[00]\n01+01\n00=[01]','B')],'00=xy')]
labels={k:[item[0],item[0]+' subset with '+item[2]+' / CPython WASI'] for k,item in zip(wrap,items)}
def register(reg):
 for k,(_,ref,_,tests,_) in zip(wrap,items):
  if type(ref)==int:ref='esolangs.org/w/index.php?oldid='+str(ref)
  reg(k,'python',['-B','/tools/spr52047a/'+k[:-5]+'.py'],tests,ref)
