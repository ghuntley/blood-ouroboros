import json,base64
D='__INSERT_TABLE__'
def reqexpr(s):
 def b64(t):return '(b64decode `'+base64.b64encode(t.encode()).decode()+'`)'
 a,b=s.split(D)
 return '(concat '+b64(a)+' `'+D+'` '+b64(b)+')\n'
def ile(s):
 assert s.endswith('\n') and '"' not in s and chr(92) not in s
 return 'println("'+s[:-1]+'");\n'
def loft(s):
 assert s.endswith('\n')
 return 'fn main() { println!("{}", '+json.dumps(s[:-1],ensure_ascii=False).replace(chr(96),chr(92)+"x60")+'); }\n'
wrap=dict(reqexpr=reqexpr,ile=ile,loft=loft)
labels={'reqexpr':['Reqlang Expression Language','reqlang-expr'],'ile':['Ile','ile'],'loft':['Loft','loft']}
def register(reg):
 reg('reqexpr','teamrustbl',['reqexpr'],[('(concat `a` `b`)','ab'),('(uppercase `abc`)','ABC')],'github.com/testingrequired/reqlang-expr')
 reg('ile','teamrustbl',['ile'],[('println(6*7);','42\n'),('println("Hi");','Hi\n')],'github.com/left-alert-chaos/ile')
 reg('loft','teamrustbl',['loft'],[('fn main() { println!("{}", 6*7); }','42\n'),('fn main() { println!("Hi"); }','Hi\n')],'github.com/themackabu/loft')
