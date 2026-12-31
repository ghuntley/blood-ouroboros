"""Literal emitter chain. Each expansion is an independent transformation."""
import json,string
D='__INSERT_TABLE__'
ABC='0123456789abcdefX'
def unenc(s):return ''.join(':'+str(ord(c))+'.' for c in s)
def unbaby(s):
 return D.join(map(unenc,s.split(D))).removesuffix('.')
def ulsl(s):
 assert '"' not in s and '\n' not in s
 return 'o "'+s+'"'
def tepcs(s):
 assert ';' not in s and '!' not in s
 return '~~~!\n~^'+s+'!'
chars='.:0123456789~!\n^o "'
var=dict(zip(chars,string.ascii_lowercase))
def literal(s):return ''.join(var[c]+'!' for c in s)
def whenc(s):return ''.join(chr(65+ABC.index(c))+'*' for c in s)
def whizz(s):
 init=''.join(n+str(ord(c))+'+' for c,n in var.items())
 funcs=''.join(chr(65+i)+'{'+literal(unenc(c))+'}' for i,c in enumerate(ABC))
 return init+funcs+D.join(map(literal,s.split(D)))+'\n'
def converge(s):
 l,r=s.removesuffix('\n').split(D)
 return 'import Sys\nfunc main():\n    m := Dict'+json.dumps({c:whenc(c) for c in ABC})+'\n    out := "'+l+'"\n    for c := "'+D+'".iter():\n        out += m[c]\n    Sys::println(out + "'+r+'")\n'
def toffee(s):
 assert '|(' not in s
 return 'public class Output { printf('+json.dumps(s)+'); }\n'
wrap={'unbaby':unbaby,'ulsl':ulsl,'tepcs':tepcs,'whizz':whizz,'converge':converge,'toffee':toffee}
def encode(d,n):
 if n in ('unbaby','ulsl','tepcs'):return unenc(d)
 if n=='whizz':return whenc(d)
 return d
labels={
'unbaby':['UNBABTIZED','Cell arithmetic with do-while and indirect addressing / QuickJS'],
'tepcs':['TEPCS','Numeric variables, substitution and nested loop subset / CPython WASI'],
'ulsl':['Ulsl','ULSL control and literal output subset / CPython WASI'],
'whizz':['Whizz','Deterministic variables, functions and loops / QuickJS'],
'converge':['converge','Converge scalar and iterable expression subset / CPython WASI'],
'toffee':['Toffee','Toffee main class with expression interpolation / CPython WASI']}
refs={'unbaby':'UNBABTIZED&oldid=179512','tepcs':'TEPCS&oldid=89186','ulsl':'Ulsl&oldid=135589','whizz':'Whizz&oldid=188222','toffee':'Toffee&oldid=180502'}
prefix='import Sys\nfunc main():\n    '
tests={
'unbaby':[('!1,6.)1,7.@°1','42\n'),(',.@°0.~0,1.!1,°0.A1,3.-1','0\n1\n2\n'),(':65.:66','AB')],
'tepcs':[('~~~!\n~~^y^9!\n~~~~^y^3^-!\n~^;y;!','6'),('~~~!\n~~^x^2!\n~~~~~^s^4!\n~~~~^x^2^*!\n~~~~~^e^0!\n~^;x;!','32'),('~~~!\n~^OK!!','OK!')],
'ulsl':[('l 3\n o "rx"','rxrxrx'),('l 2\n l 2\n  o "a"\n o "b"','aabaab'),('o "Hello, world!"','Hello, world!')],
'whizz':[('a65+!+!','AB'),('a{b!+} b97+a*a*','ab'),('c3+n48+(n!+c-;)','012')],
'converge':[(prefix+'x := 6\n    Sys::println(x * 7)','42\n'),(prefix+'for i := [1, 4].iter():\n        Sys::println(i)','1\n4\n'),(prefix+'d := Dict{"a": "x"}\n    Sys::println(d["a"])','x\n')],
'toffee':[('public class M { var a = 8; print("d=|(a*2)"); }','d=16\n'),('public class F { printf("xyz"); print(2+3); }','xyz5\n'),('public class I { var s = "a"; printf(s); }','a')]}
bad={'unbaby':'!1000,20','tepcs':'~~~!\n~^;unknown;!','ulsl':'o who','whizz':'absent*','converge':prefix+'Sys::println(undefined)','toffee':'public class A { print(u); }'}
def register(reg):
 for key,examples in tests.items():
  js=key in ('unbaby','whizz')
  path='/tools/spire48662a/run.'
  args=['--std','--script',path+'js',key] if js else ['-B',path+'py',key]
  ref='convergepl.org/documentation/2.0/quick_intro/' if key=='converge' else 'esolangs.org/w/index.php?title='+refs[key]
  reg(key,'qjs' if js else 'python',args,examples,ref)
