import json
D='__INSERT_TABLE__'
def rtl(s):
 assert s.isascii()
 txt=s.translate(str.maketrans({'#':'#HASH#','"':'#QUOTE#','\n':'#NL#','\t':'#TAB#','\r':'#CR#'}))
 return 'TITLE Emit;\nLET NL=10;\nLET TAB=9;\nLET CR=13;\nLET HASH=35;\nLET QUOTE=34;\nEXT PROC(REF ARRAY BYTE) TWRT;\nENT PROC RRJOB()INT;\nTWRT("'+txt+'");\nRETURN(1);\nENDPROC;\n'
def adina(s):return 'english()\ndisplay '+json.dumps(s)+'\n'
def internet(s):return json.dumps(s)
keys={' ':'space',',':'comma',']':'rightbracket','[':'leftbracket','"':'doublequote','\n':'enter','\r':'returnkey','\t':'tab','!':'pling',':':'colon','>':'greater'}
def gui(s):
 return 'Start,Programs,Accessories,Notepad,Type:'+s.translate(str.maketrans({k:'['+v+']' for k,v in keys.items()}))
loop='\nstart:\nlen\nif 1 end\npop\nprintc\ngoto start\nend:\ndie\n'
def gpt(s):
 assert s.isascii() and not ('"' in s or any(x.isspace() for x in s))
 return 'push "'+s[::-1].replace(D[::-1],D)+'"'+loop
def frank(s):
 assert s.startswith('push "') and s.endswith('"'+loop)
 body=s[6:-1-len(loop)][::-1].replace(D[::-1],D)
 return 'data = '+json.dumps(body)+'\nputs "push \\"" + data.chars.reverse.join("") + "\\""\n'+''.join('puts '+json.dumps(x)+'\n' for x in loop.strip().splitlines())
wrap={'frankie10':frank,'stackgpt10':gpt,'guiss10':gui,'internet10':internet,'adina10':adina,'rtltwo10':rtl}
meta={
 'frankie10':('Frankie','bindings, character vectors, output','github.com/atejada/Frankie',[
 ('a = "abc"\nputs a.chars.reverse.join("-")','c-b-a\n'),
 ('puts 6 * 7\nputs "up" + "down"','42\nupdown\n'),
 ('n = 4\nputs n + 5','9\n')]),
 'stackgpt10':('Stack-gpt','integer stack, jumps, character blocks','esolangs.org/w/index.php?title=Stack-gpt&oldid=190951',[
 ('push 6\npush 7\n*\nprint','42\n'),('push 81\ndupe\nprintc\nprintc','QQ'),(gpt('ABC123'),'ABC123')]),
 'guiss10':('GUISS','Notepad and Calculator event simulation','rosettacode.org/wiki/Category:GUISS',[
 ('Start,Programs,Accessories,Calculator,Button:3,Button:[plus],Button:2,Button:[equals]','5'),
 ('Start,Programs,Accessories,Calculator,Button:1,Button:2,Button:[hyphen],Button:8,Button:[equals]','4'),
 (gui('Hello, World!'),'Hello, World!')]),
 'internet10':('!INTERNET','implicit stack output and length','esolangs.org/w/index.php?title=!INTERNET&oldid=170617',[
 ('"hello"$','5'),('3 7 +.','10'),('"abc""de"+','abcde')]),
 'adina10':('Adina','English-mode loops and display','rosettacode.org/wiki/Category:Adina',[
 ('english()\nfor\n  $ i 3\n  displayln i','0\n1\n2\n'),
 ('english()\nfor\n  $ i 4\n  for\n    $ j i\n    display "*"','******'),
 ('english()\ndisplay "a"\ndisplayln "b"','ab\n')]),
 'rtltwo10':('RTL/2','integer LET expressions and byte strings','rosettacode.org/wiki/Hello_world/Text#RTL/2',[
 (rtl('Hello #!\n'),'Hello #!\n'),(rtl('a').replace('LET NL=10;','LET X=6*11;').replace('TWRT("a")','TWRT("#X#")'),'B'),(rtl('b').replace('LET NL=10;','LET X=70-5;').replace('TWRT("b")','TWRT("#X##X#")'),'AA')])}
labels={k:[name,desc+' subset / '+'CPython WASI'] for k,(name,desc,_,_) in meta.items()}
negative='!bad'
def register(reg):
 for k,(_,_,ref,tests) in meta.items():
  vm,args=('python',['-B','/tools/arc49710a/gpt.py']) if k=='stackgpt10' else ('python',['-B','/tools/arc49710a/run.py',k])
  reg(k,vm,args,tests,ref)
