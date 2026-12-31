import re
from json import dumps
def sieve(s):
 assert s.endswith('\n') and '\r' not in s
 return 'require "reject";\nreject text:\n'+re.sub(r'^\.', '..', s,flags=re.M)+'.\n;\n'
def line(s):
 assert s.endswith('\n') and s.isascii()
 return 'println('+dumps(s[:-1])+')\n'
def klingphix(s):
 code=[':q 34 tochar print ; :b 92 tochar print ;']
 for value in re.findall(r'[^"\\\n]+|"+|\\+|\n+',s):
  op={'"':'q','\\':'b','\n':'nl'}.get(value[0])
  if op is None:code.append('"'+value+'" print')
  elif len(value)>10:code.append(str(len(value))+' [ drop '+op+' ] for')
  else:code.extend([op]*len(value))
 return ' '.join(code)+'\n'
wrap={'sieve':sieve,'aikido':line,'komodo':line,'klingphix':klingphix}
labels={'sieve':['Sieve','Sieve string tests and reject reason / QuickJS'],'aikido':['Aikido','Aikido scalar statements and slices / QuickJS'],'komodo':['Komodo','Komodo scalar expressions and named functions / QuickJS'],'klingphix':['Klingphix','Klingphix stack words and quotations / QuickJS']}
tests={
'sieve':[('require ["variables","reject"]; set :upper "a" "red"; if string :is "${a}" "RED" { reject "${a}!"; } else { reject "no"; }','RED!'),('require ["variables","reject"]; set "a" "forest"; if not string :contains "${a}" "rest" { reject "no"; } else { reject "yes"; }','yes'),('require "reject"; reject text:\n..abc\n.\n;','.abc\n')],
'aikido':[('var a = 6\nprintln("n=" + (a * 7))','n=42\n'),('const t = "water"\nvar n = 1\nprintln(t[n:n+2])','ate\n'),('var k = 10\nk = k % 3\nprintln(k)','1\n')],
'komodo':[('let prod(a,b) := a*b\nprintln(prod(6,7))','42\n'),('let a := "go"\nprint(a*3 + "!")','gogogo!'),('let f(x) := x ** 2 + 3\nprintln(f(4))','19\n')],
'klingphix':[(':mul * ; 6 7 mul print nl','42\n'),('3 [ drop 65 tochar print ] for','AAA'),('"a" "b" chain print nl 2 dup power print','ab\n4')]}
def register(reg):
 for k in tests:
  ref='www.rfc-editor.org/rfc/rfc5228' if k=='sieve' else 'rosettacode.org/wiki/Category:'+labels[k][0]
  reg(k,'qjs',['--std','--script','/tools/pulse26a.js',k],tests[k],ref)
