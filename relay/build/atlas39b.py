"""Frosty list construction and string output."""
import re
def encode(s):
 assert s.isascii()
 if not s:return '+0/0/$0/0/!0/'
 out=[]
 for part in re.findall(r'[^/*\x00-\x1f\x7f]+|.',s,re.S):
  if part.isdigit() or part[0] in '*/' or not 32<=ord(part[0])<=126:
   out.extend('+0/%d/'%ord(c) for c in part)
  else:
   out.append('+0/'+part+'/')
 return ''.join(out)+'!0/'
wrap={'frosty':encode}
labels={'frosty':['Frosty','Local Frosty integer-list machine / Python WASI']}
controls=[
 ('+0/8/x0/0/*0-0*/7/.*0-0*/','56'),
 ('+0/ABC/~0/1/90/$0/0/!0/','ZC'),
 ('+0/ABCDE/+1/88/[0/1/1/4/!1/','XBCD'),
 (':3/4/.*i-3*/#3/','43210'),
 ('+0/10/>5/*0-0*/4/,88/}4/=10/*0-0*/6/,89/}6/','Y'),
 (encode('x/12*4/\n"\\'),'x/12*4/\n"\\')]
def register(reg):reg('frosty','python',['-B','/tools/atlas39b/frosty.py'],controls,'esolangs.org/w/index.php?title=Frosty&oldid=162153')
