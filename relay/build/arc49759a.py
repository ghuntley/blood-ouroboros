import json
D='__INSERT_TABLE__'
class Encoded(str):pass
def encode(s,code,head='',tail=''):
 assert s.isascii() and s.count(D)==1
 x=Encoded(head+D.join(code(p) for p in s.split(D))+tail)
 x.original=s
 return x
def bcode(s):return ''.join(str(ord(c))+'\nVv\n' for c in s)
def vcode(s):return ''.join(str(ord(c))+' fin\n' for c in s)
def ves(s):return encode(s,vcode,'taispeain\n','#\n')
def bbox(s):return encode(s,bcode)
def imeight(s):
 x=s.original
 assert x.endswith('\n') and '"' not in x and '\n' not in x[:-1]
 return 'X="'+x[:-1]+'"+CHR$(10)\nPRINT "taispeain"\nFOR I=1 TO LEN(X)\nPRINT STR$(ASC(MID$(X,I,1)))+" fin"\nNEXT I\nPRINT "#"\nEND\n'
def kv(s):
 raw=''.join("' + chr("+str(ord(c))+") + '" if c in "'\"\\\n" else c for c in s.original)
 return "Label:\n    text: ''.join(str(ord(c)) + chr(10) + 'Vv' + chr(10) for c in ('"+raw+"'))\n"
def date(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 return '0:'+s
def forwards(s):return json.dumps(s)+' print\n'
wrap={'kv59':kv,'bbox59':bbox,'imeight59':imeight,'ves59':ves,'date59':date,'fwds59':forwards}
labels={'kv59':['Kv','Local widget tree and scalar property binding subset / CPython WASI'],'bbox59':['BinaryBoxed','Numeric stack, box and jumps / CPython WASI'],'imeight59':['Imeight','Local FOR and expression evaluator / CPython WASI'],'ves59':['VES++','Local multilingual expression, loop and print evaluator / CPython WASI'],'date59':['DateFuck','Hex state dialogue machine, one deterministic choice / CPython WASI'],'fwds59':['Forwards','Left-to-right scalar composition and arithmetic subset / CPython WASI']}
refs=['github.com/kivy/kivy/blob/2.3.1/doc/sources/guide/lang.rst']+['esolangs.org/w/index.php?title='+s for s in ('BinaryBoxed&oldid=208738','Imeight&oldid=81271','VES%2B%2B&oldid=74291','DateFuck&oldid=30329','Forwards&oldid=84785')]
tests={
 'kv59':[("Label:\n    text: 'xy'*3\n","xyxyxy"),("#:set n 7\nLabel:\n    text: str(n*6)\n","42"),("BoxLayout:\n    Label:\n        text: '-'.join(chr(ord(c)+1) for c in 'ab')\n    Label:\n        text: '!'\n","b-c!")],
 'bbox59':[("6\n7\nvVvV\nVV\n","42 "),("60\nvV\n5\nvv\nvVVv\nVv\n","A"),("4\nvVV\n5\nVV\nvvvv\nVvvV\nVV\n","0 ")],
 'imeight59':[("A=6\nPRINT A*7\nEND\n","42\n"),('X="AB"\nFOR I=1 TO LEN(X)\nPRINT ASC(MID$(X,I,1))\nNEXT I\nEND\n',"65\n66\n"),('PRINT CHR$(90)+STR$(10)\nEND\n','Z10\n')],
 'ves59':[("taispeain\n72 fin\n105 fin\n#\n","Hi"),("@x er 6 fin\ntaispeain\n@x vezes 7 fin\n#\n","*"),("@x er 65 fin\naika haakje_begin @x < 68 haakje_eind fa_inizio\ntaispeain\n@x fin\n#\n@x er @x mas 1 fin\nfa_fine\n","ABC")],
 'date59':[("0:Hello\n","Hello\n"),("0:A\n\tA:go\nB:skip\nA:Z\n\t1:go\n","A\nZ\nskip\n"),("0:one\n  5:yes\n1:no\n5:done\n  5:exit\n","one\ndone\n")],
 'fwds59':[("3 * + 2 print\n","15"),("5 + 3 / 2 ** 2 println\n","16\n"),('"xyz" reverse print\n','zyx')]}
tests['imeight59'].append(("PUSH 10\nPUSH 6\nPULL X\nPULL Y\nPRINT Y-X\nEND\n","4\n"))
bad=["Label:\n    text: unknown(1)\n","Vv\n","NEXT X\n","taispeain\n@missing fin\n#\n","0:foo\n  1:x\n  2:y\n",'+ "x"\n']
def register(reg):
 for k,ref in zip(wrap,refs): reg(k,'python',['-B','/tools/arc49759a/run.py',k],tests[k],ref)
