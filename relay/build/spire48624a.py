import json,html
def dom(s):
 assert not any(ord(c)<32 and c not in '\n\t' for c in s)
 return xml(('TYPE',s))+'\n'
def xml(*commands):
 return "<code><function name='main' id='1'>"+''.join('<line><command>'+op+'</command>'+''.join(f'<arg{i}>'+html.escape(x)+f'</arg{i}>' for i,x in enumerate(args,1))+'</line>' for op,*args in commands)+'</function></code>'
def vmain(body):return 'function main ()\n'+body+'\nexit\nend function\n'
def vpp(s):
 assert '"' not in s and s.endswith('\n') and '\n' not in s[:-1]
 return vmain('command (0x0005,"'+s[:-1]+'",null)')
def idk(s):
 assert '\n' not in s
 return 'openC\nmovLoc\n2\nextract\nmovVar\n'+s+'\nexecute\ncloseC\n'
def nlr(s):
 assert '\n' not in s
 return '>#'+s.replace(chr(92),chr(92)*2).replace('"',chr(92)+'"')+'"'
def seph(s):
 assert s.isascii()
 return json.dumps(s).replace('#{',r'\#{')+' print'
def xih(s):
 assert s.isascii() and '\0' not in s
 return '45*ytm0=3bo4jle'.ljust(20)+s
wrap=dict(tcdom=dom,vplus24=vpp,idk24=idk,nlrnis=nlr,seph=seph,xihcute=xih)
labels={
 'tcdom':['Turing Complete DOM Programming Language','Structured XML command and function evaluator / CPython WASI'],
 'vplus24':['V++','V++ integer, variable and numeric command subset / CPython WASI'],
 'idk24':['IDK','Register, jump and stack interpreter / CPython WASI'],
 'nlrnis':['NLRNIS','String variables, replacement, output and restart / CPython WASI'],
 'seph':['Seph','Seph value, number and IO message subset / CPython WASI'],
 'xihcute':['Xihcute','Address-extended Xihcute stack and memory VM / WASI C']}
refs={'tcdom':'Turing_Complete_DOM_Programming_Language&oldid=190858','vplus24':'V%2B%2B&oldid=142988','idk24':'IDK&oldid=136562','nlrnis':'NLRNIS&oldid=90291','xihcute':'Xihcute&oldid=46745'}
def testid(x):return 'openC\n'+x+'\ncloseC'
tests={
'tcdom':[(xml(('SET INT','x','7'),('SET INT','y','6'),('MULTIPLY','z','x','y'),('PRINT VAR','z')),'42\n'),(xml(('SET STRING','a','a&'),('ADD','b','a','a'),('TYPE VAR','b')),'a&a&'),(dom('abc<"\n'),'abc<"\n')],
'vplus24':[(vmain('define r as number = 0\nvppmath :: add (r,5,7,null)\ncommand (0x0004,r,null)'),'12'),(vmain('define a as number = 6\nvppmath :: add (a,a,a,null)\nvppmath :: add (a,a,1,null)\ncommand (0x0005,a,null)'),'13\n'),(vpp('A,B\n'),'A,B\n')],
'idk24':[(testid('movLoc\n1\nmovLoc\n2\nextract\nmovVar\nA\nexecute\nextract\nexecute\nmovVar\nB\nexecute'),'A'),(testid('movLoc\n2\nextract\nextractX\nisolate\nisolateX\nextract\nmovVar\nz\nexecute\nexecute'),'zz'),(idk('hello'),'hello')],
'nlrnis':[('>xabcdef"/#x','fedcba'),('>sabba">ab">cxy"$#sac','axyxya'),('>n65".#n','A'),(nlr('say "hello"'),'say "hello"')],
'seph':[('x = 6\n(x * 7) println','42\n'),('(8 - 2) print\n(3 < 2) println','6false\n'),(seph('text\n'),'text\n')],
'xihcute':[('67*n2ne','422'),('55+5*mo1+oe','23'),('55*48*3+s55*goe','#'),(xih('stack\n'),'stack\n')]}
bad={'tcdom':xml(('TYPE VAR','missing')),'vplus24':vmain('command (0x0005,undefined,null)'),'seph':'missing print','idk24':testid('extract'),'nlrnis':'*u','xihcute':'+e'}
def register(reg):
 for k,v in tests.items():
  url='github.com/seph-lang/seph' if k=='seph' else 'esolangs.org/w/index.php?title='+refs[k]
  if k=='xihcute':reg(k,'spire48624a',[],v,url)
  else:reg(k,'python',['-B','/tools/spire48624a.py',k],v,url)
