import json
D='__INSERT_TABLE__'
class Source(str):pass
letters={'(':'brac',')':'cket','=':'eq',chr(10):r'\n',chr(9):r'\t',' ':r'\s',"'":r"\'",chr(92):r'\\'}
def letter(c):return "'"+letters.get(c,c)+"'"
def data(t):return t.translate({i:letter(chr(i))+' , ' for i in range(128)})
def literal(t):return '([ '+' , '.join(map(letter,t))+' ])'
head='([ '
def vector(s):
 return head+D.join(data(t) for t in s[:-1].split(D))+letter(s[-1])+' ])'
tail=(' ])=raw '
      "(raw nil (=h =t (t h cons) '_' cons) list_fold)=floor "
      "(raw nil (=h =t (t "+letter(chr(92))+" cons) '/' cons) list_fold)=base "
      +literal('{@')+'=start '+literal('"[^]}\n)')+'=middle '+literal('/\\/\\|(')+'=last '
      +'(((((last base list_append) middle list_append) floor list_append) start list_append) putc string_output_core) main\n')
def rev(z):
 s=z.orig
 assert s and not s.endswith(D) and set(s)<=set(map(chr,range(32,127)))
 out=Source(vector(s)[:-3]+tail);out.raw=s
 return out
def gcode(s):
 import goteamga
 return goteamga.gcode(s).removesuffix('\n')
def lit(t):
 return "'"+json.dumps(t)[1:-1].replace(chr(92)+'"','~R2~').replace("'","~R3~")+"'"
def taipan(z):
 s=z.raw
 assert '~R2~' not in s and '~R3~' not in s
 def expr(t):
  if not t:return "''"
  import re
  return '+'.join(('chr('+str(ord(c))+')') if c in [chr(39),chr(34),chr(92),chr(10)] else "'"+c+"'" for c in re.findall(r'[^"\x27\\\n]+|["\x27\\\n]',t))
 s1='string.replace(string.replace('+lit(s[1:-1])+",'~R2~',chr(34)),'~R3~',chr(39))"
 # Replacing the empty string inserts a separator at both ends and between characters.
 result='string.replace('+s1+",'',"+expr("' , '")+")"
 for c in letters:
  if c in s[1:-1]:
   result='string.replace('+result+','+expr("'"+c+"'")+','+expr(letter(c))+')'
 return "import string show("+expr(head+letter(s[0])[:-1])+'+'+result+'+'+expr(letter(s[-1])[1:]+tail[:-1])+')\n'
wrap={'rev58':rev}
prior={'taipan':taipan,'gcodevi':gcode}
labels={'rev58':['Revapp','Right-associative lists, numeric combinators and world output actions / WASI SDK 35']}
tests={'rev58':[("('A' putc) main",'A'),("((6 7 mul) putc) main",'*'),("(('A' one plus) putc) main",'B'),('('+literal('abc')+' putc string_output_core) main','abc')]}
def register(reg):
 reg('rev58','sky58010c',[],tests['rev58'],'esolangs.org/w/index.php?title=Revapp&oldid=178427')
