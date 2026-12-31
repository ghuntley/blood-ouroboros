from urllib.parse import quote
import json
D='__INSERT_TABLE__'
class Src(str):pass
def code(s,t):
 x=Src(t);x.target=s
 return x
def boo(s):
 assert '(' not in s and ')' not in s
 return '('+s+')\n'
def rev(s):return s[::-1].replace(D[::-1],D)
def rat(s):
 assert not any(c in s for c in ('"','\n','$'))
 return code(s,'"'+rev(s)+'".\n')
def amit(s):return code(s,D.join(''.join(str(c)+'!' for c in seg.encode()) for seg in s.split(D)))
def leb(s):return code(s,D.join(''.join('GAU '+str(c)+'\n' for c in seg.encode()) for seg in s.split(D))+'DAK\n')
def dog(s):return code(s,D.join(''.join('1\ndog\n0\n'+str(c)+'\n' for c in seg.encode()) for seg in s.split(D)))
def lispy(s):
 from goteamw import single
 t=s.target.target
 assert t.isascii()
 return "(var s "+single(t)+") (var p (s.split '')) (var m (p.map (function (x) (+ (x.charCodeAt 0) (String.fromCharCode 33))))) (var n (m.join '')) (var a (n.split '')) (var b (a.reverse)) (std.out.puts (String.fromCharCode 34)) (std.out.puts (b.join '')) (std.out.puts (String.fromCharCode 34 46 10))\n"
def cor(s):
 t=s.target
 assert t.isascii()
 literal=json.dumps(t)[1:-1].replace("'",r"\x27").replace('$',r'\x24')
 return "func init() { console.log('"+literal+"'.split('').map(func(c) { return 'GAU '+c.charCodeAt(0)+'\\n' }).join('')+'DAK') }\n"
def toy(s):
 t=s.target
 return "def show(c):\n return decodeURIComponent('1%0Adog%0A0%0A')+c.charCodeAt(0)\ndef emit(x):\n console.log(x.split('').map(show).join(decodeURIComponent('%0A')))\nemit(decodeURIComponent('"+quote(t.encode().decode('latin1'),safe='')+"'))\n"
def table(d,k):
 if k=='rat35':return rev(amit(d))
 if k=='amit35':return amit(d)
 if k=='dog35':return dog(d)
 if k=='leb35':return leb(d)[:-4]
 return d
wrap={'rat35':rat,'amit35':amit,'boolet35':boo,'dog35':dog,'leb35':leb}
labels={k:[name,desc+' subset / CPython WASI'] for k,name,desc in [
 ('boolet35','Boolet','Bit stack, lambda calls and predicates'),
 ('rat35','Rat of choice','Indexed storage, reversal, arithmetic and conditional skip'),
 ('amit35','Amit','Integer stack, pair arithmetic, rotations and output'),
 ('dog35','Dog (BobSoftOfficial)','Sequential dog sums, character, numeric and break operations'),
 ('leb35','3LEB','Named variables, arithmetic, stack and output')]}
refs=dict(zip(labels,['Boolet&oldid=113864','Rat_of_choice&oldid=201355','Amit&oldid=158536','Dog_(BobSoftOfficial)&oldid=179491','3LEB&oldid=76679']))
controls={
 'boolet35':[('01|','1'),('11=~','0'),('((Hi))1?','Hi'),('10/$','001')],
 'rat35':[('+^++,v,','21'),('8--.','6'),('"!iH".','Hi!'),('52+.', '26')],
 'amit35':[('6 7*_','42'),('30 35+!!','AA'),('9 2D^+_','14'),('1 2 3 3%_', '2')],
 'dog35':[('1\ndog\n0\n65','A'),('2\ndog\n-1\n98','b'),('1\ndog\n3\n0\n1\ndog\n0\n65',''),('20\ndog\n22\n0','42')],
 'leb35':[('PEB [p] 7\nAMY [p] 6\nJAO [p]\nDAK','42'),('RAY 65\nMIG [k]\nGAU [k]\nDAK','A'),('PEB [a] 17\nROV [a] 5\nJAO [a]\nDAK','2')]}
bad=dict(boolet35='!',rat35='"unclosed',amit35='*',dog35='0\ndog\n1',leb35='MIG [a]\nDAK')
def register(reg):
 for k in labels:reg(k,'python',['-B','/tools/arc49735a/'+k+'.py'],controls[k],'esolangs.org/w/index.php?title='+refs[k])
def rill(item):
 from teamjsat import codes,q,emit,head
 import re
 s=item.target
 chars=set(s.replace(D,'')+'0123456789Xabcdef')
 letters=set(''.join(codes.values()))
 free=iter(c for c in 'Zz@%#~!/&*' if c not in chars|letters)
 lookup={c:next(free) for c in sorted(letters&chars)}
 t=chr(9)
 x=q(t+s)
 for c in sorted(chars):
  bits=emit(c).translate(str.maketrans(lookup))
  x+=' -> .replace_all('+q(re.escape(c) if c in r'\.^$()[]{}?*+|' else c)+','+q(bits)+')'
 for c,v in [(m,k) for k,m in lookup.items()]+[(t,head)]:x+=' -> .replace_all('+q(re.escape(c) if c in "$*" else c)+","+q(v)+')'
 return x+'\n'
