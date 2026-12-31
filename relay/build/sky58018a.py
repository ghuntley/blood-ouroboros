import json
D='__INSERT_TABLE__'
class Plan(str):pass
def digit(n):return f'{n//18}{n//9-n//18}+9*{n%9}+P'
def enc(s):return s.translate({i:digit(i) for i in range(128)})
def push(n):
 assert 0<=n<8**6
 return '0'+''.join('8*'+c+'+' for c in format(n,'06o'))
ret='38*2+c'
def machine(s):
 a,b=s.split(D)
 assert s.isascii() and '\0' not in s
 v=Plan(push(28+8*len(b))+'c0'+enc(b)+'!0'+enc(a)+D+ret)
 v.parts=a,b
 return v
def osu(m):
 first=m.split(D)[0]
 v=Plan('\n\n    '+first+D+' '*(5+len(first)+len(ret))+'X')
 v.parts=m.parts
 return v
def table(d,k):
 code=enc(d)
 if k=='hvm18':return code
 if k=='osu18':return code+ret+' '+chr(92)+'\n'+' '*len(code)
 raise KeyError(k)
def generator(t):
 from ivy50661a import grammar
 a,b=t.parts
 def literal(text):return 'printf("%s",'+json.dumps(text)+'); '
 def echo(n):
  ref='$'+str(n)+'[i]'
  return 'for (int i=0; $'+str(n)+'[i]; ++i) printf("%d%d+9*%d+P",'+ref+'/18,'+ref+'/9-'+ref+'/18,'+ref+'%9); '
 body=literal('\n\n    '+push(28+8*len(b))+'c0')+echo(2)+literal('!0')+echo(1)
 body+=literal(ret+' '+chr(92)+'\n')
 body+='for (int i=0; $1[i]; ++i) printf("        "); for (int i=0; $2[i]; ++i) printf("        "); '
 body+=literal(' '*(5+29+len(ret))+'X')
 return grammar('s: begin end { '+body+'};\nbegin: %empty { $$ = '+json.dumps(a+D)+'; };\nend: %empty { $$ = '+json.dumps(b)+'; };',True)
wrap={'bison61':generator,'osu18':osu,'hvm18':machine}
labels={'hvm18':['Hack VM','Signed integer stack, calls, RAM and byte output / C17 WASI'],'osu18':['(*U','Grid pointer, moving mirrors and collision model / CPython WASI']}
refs={'hvm18':'www.hacker.org/hvm/','osu18':'esolangs.org/w/index.php?title=(*U&oldid=167090'}
controls={
 'hvm18':[('89*P!','H'),('67*0>0<p','42'),('43-0^+p','2'),('5c1p!9p$','91')],
 'osu18':[('       Y\n\n    A /','A'),('\n      Q   Y\n    A / B /\n      V','AB'),('\n\n    Hi '+chr(92)+'\n       Z','Hi'),('\n      Z\n    a /','a'),('\n\n    AλB '+chr(92)+'\n        Z','A\nB')],
 'bison61':[('%define api.value.type {const char *}\n%%\ns: w { for(int i=0; $1[i]; ++i) printf("%d;", $1[i]%10); }; w: %empty { $$="AZ"; };\n%%\n','5;0;')]}
bad={'osu18':'\n\n    A','hvm18':'+','bison61':'%%\ns: missing {printf("%d",$1);};\n%%'}
def register(reg):
 import ivy50661a as old
 reg('bison61','python',['-B','/tools/sky58018a/bison.py','bison61'],old.tests['bison61']+controls['bison61'],'github.com/akimd/bison/blob/v3.8.2/doc/bison.texi')
 reg('hvm18','sky58018a',[],controls['hvm18'],refs['hvm18'])
 reg('osu18','python',['-B','/tools/sky58018a/osu.py'],controls['osu18'],refs['osu18'])
