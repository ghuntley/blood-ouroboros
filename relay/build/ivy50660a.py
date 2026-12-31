from json import dumps
D='__INSERT_TABLE__'
class Frame(str):pass
def link(target,text):
 t=Frame(text);t.origin=getattr(target,'origin',target)
 return t
def nums(s):return s.translate({i:'*'+str(i)+' ' for i in range(128)})
def emoji(s):return s.translate({i:'🔢'+str(i)+'⏹️📤' for i in range(128)})
def staged(s,f):
 assert s.isascii()
 return D.join(f(p) for p in s.split(D))
def numbers(s):return link(s,staged(s,nums)+'33')
def dolphin(s):
 assert '"' not in s and '\n' not in s
 return link(s,'     @\n>\'A!^A"'+s+'"0\n   <\n')
def emojis(s):return link(s,staged(s,emoji)+'\n')
def table(d,k):
 if k in ('numbers60','dolfin60'):return nums(d)
 if k=='emojistack60':return emoji(d)
 return d
def qt(t):
 return ('var src='+dumps(t.origin)+';var parts=[],codes=[];for(var k=0;k<128;k++)codes[k]=qsTr("*%1 ").arg(k);'
 'for(var i=0;i<src.length;i+=8192){var a=[];for(var j=i;j<src.length&&j<i+8192;j++)a.push(codes[src.charCodeAt(j)]);parts.push(a.join(""));}'
 'print("     @\\n>\'A!^A\\""+parts.join("")+"33\\"0\\n   <");\n')
def odia(t):
 return ('dhara chr = String.fromCodePoint\ndhara push = chr(128290)\ndhara endop = chr(9209,65039,128228)\n'
 'dhara tbl = []\ndhara src = '+dumps(t.origin)+'\ndhara out = ""\ndhara i = 0\n'
 'jebe i < 128\ntbl[chr(i)] = push+i+endop\ni += 1\nsesa\ni = 0\n'
 'jebe i < src.length\nout += tbl[src[i]]\ni += 1\nsesa\ndekha out\n')
def oxide(s):return 'fn main() {\n print('+dumps(s)+');\n}\n'
def melon(s):
 assert s.endswith('\n')
 return ''.join('Say:'+x+'\n' for x in s[:-1].split('\n'))+'End\n'
def speak(s):
 assert s.endswith('\n')
 return ''.join('"'+x.replace('"','""')+'"\n' for x in s[:-1].split('\n'))
wrap=dict(oxide60=oxide,melon60=melon,speak60=speak,dolfin60=dolphin,numbers60=numbers,emojistack60=emojis)
labels={
 'melon60':['MelonBasic','Screen, variable and line control / CPython WASI'],
 'oxide60':['Oxide','tuqqu Oxide main, let, arithmetic, casts and output / CPython WASI'],
 'speak60':['Speakeasy','Scalar and vector expression console / CPython WASI'],
 'numbers60':['Numbers','Xorol numeric operations, two stacks and character output / CPython WASI'],
 'dolfin60':['Dolfins grace','One swimmer, mirrors, portals, strings and arithmetic / CPython WASI'],
 'emojistack60':['EmojiStack','Stack, integer operators, branches and Unicode output / CPython WASI']}
refs=dict(melon60='rosettacode.org/wiki/Category:MelonBasic?oldid=299792',oxide60='github.com/tuqqu/oxide-lang/blob/master/README.md',speak60='en.wikipedia.org/wiki/Speakeasy_(computational_environment)',numbers60='esolangs.org/wiki/Numbers',dolfin60='esolangs.org/wiki/Dolfins_grace',emojistack60='esolangs.org/wiki/EmojiStack')
def ox(x):return 'fn main() {\n'+x+'\n}\n'
samples={
'oxide60':[(ox('let x = 7;\nprintln(x*6 as str);'),'42\n'),(ox('print(7+4 as str);'),'11'),(ox('let x = "a";\nprint(x);'),'a')],
'melon60':[('Set:first\nSay:"var"\nEnd','first\n'),('Goto:3\nSay:bad\nSay:yes','yes\n'),('Say:first\nSay:second\nDelete:1\nEnd','second\n')],
'speak60':[('X=6\nx*7','42\n'),('a=ints(7)\nnoels(a)','7\n'),('ints(3)','1 2 3\n'),('a="ok"\na','ok\n')],
'numbers60':[('*7 *6 12 30','42'),('20 65 16 31','B'),('*65 24 21 *66 33','AB'),('*1 40 30','1')],
'dolfin60':[('>67*#<','42 '),('>"iH"^^<','Hi'),('>91+#<','10 '),(dolphin('read'),'read')],
'emojistack60':[('🔢60⏹️🔢5⏹️➕📤','A'),('🔢33⏹️😄➕📤','B'),('🔢0⏹️❓🔢65⏹️📤❗🔢67⏹️📤','C'),('🔢7️⃣3️⃣⏹️📤','I')]}
bad=dict(oxide60=ox('print(z);'),melon60='Goto:10',speak60='missing',numbers60='26',dolfin60='>^<',emojistack60='📤')
def register(reg):
 for k in labels:reg(k,'python',['-B','/tools/ivy50660a.py',k],samples[k],refs[k])
