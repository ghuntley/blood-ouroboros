D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
def color(c):
 return chr(97+alpha.index(c)) if c in alpha else 'w'+chr(ord(c)//26+97)+chr(ord(c)%26+97)
def table(d):return ''.join(color(c)+' z\n' for c in d)
class Source(str):pass
def encode(s):
 assert s.isascii()
 keys=sorted(set(s.replace(D,'')+alpha));out=['#define keyword z red','emergencyMeeting red','#define keyword end'];before=0
 for c in keys:
  k=color(c);out.append('#define color '+k)
  if before:out.append(k+' wasWith '+color(chr(before)))
  n=ord(c)-before
  out.extend([k+' killed']*(n//10));out.extend([k+' vented']*(n%10));before=ord(c)
 p=Source('\n'.join(out)+'\n'+D.join(table(t) for t in s.split(D)));p.raw=s;return p
controls=[('cyan killed\ncyan vented\nreport cyan','11'),('#define suspect red\nsus red\nemergencyMeeting','A'),('#define color autumn\n#define keyword twice blue\nblue vented\nblue vented\n#define keyword end\nautumn twice\ncyan wasWith autumn\nreport cyan','2'),('#define suspect red\nsus red\nhe vented\nemergencyMeeting red','B')]
bad='burgundy killed'
# registered
wrap={'sus23':encode}
labels={'sus23':['SusLang','SusLang color registers, byte arithmetic, selection, assignment, color definitions, unary keyword expansion, decimal and ASCII output subset / CPython WASI']}
def register(reg):reg('sus23',"python",["-B","/tools/sky58023a.py"],controls,'github.com/zenonet/SusLang/blob/0b365b3adac2e8c3a578bf97006d2987f370fdda/syntax.md')
