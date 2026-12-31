D='__INSERT_TABLE__'
class Code(str):pass
def encode(s):return s.translate({ord(c):'⁄'+str(ord(c))+'⁄⎙' for c in set(s)})
def setup(s):
 rows=['\\one\\{}0+']
 for c in sorted(set(s.replace(D,'')+'0123456789Xabcdef')):
  n=str(ord(c));rows.append('\\'+n+'\\{}“'+c+'”!⁄'+n+'⁄Ⓧ⁄one⁄⁄'+n+'⁄')
 return '\n'.join(rows)+'\n'
def rep(name):return '⁄'+name+'⁄'
def letters(t):
 import sun56052a as a
 s=t.orig
 rows=['\\i\\{}0+']
 stored={}
 def store(name,word):
  dest=rep(name)
  if len(word)==1:
   op='“'+word+'”!'+dest+'Ⓧ⁄i⁄'+dest
  else:
   x=label(word[:-1]);y=label(word[-1])
   op='𝍌⁄i⁄'+rep(x)+dest+'𝍌⁄i⁄'+rep(y)+dest+'＋'+dest
  rows.append('\\'+name+'\\{}'+op)
  stored[word]=name
  return name
 def label(word):
  if word not in stored:return store('x'+str(len(word))+'a'+str(len(stored)),word)
  return stored[word]
 for c in sorted(set(s.replace(D,'')+'0123456789Xabcdef')):
  store(str(ord(c)),a.op(ord(c)))
 lead=rep(label('0'))+'⎙'+rep(label(' '))+'⎙'
 return s,'\n'.join(rows)+'\n'+lead+'\n'
def lists(s):
 assert s.isascii() and '\n' not in s and '\r' not in s
 if hasattr(s,"orig"):s,head=letters(s)
 else:head=setup(s)
 t=Code(head+D.join(map(encode,s.split(D)))+'⏱')
 t.orig=s;t.head=head
 return t
wrap={'no28_52':lists}
labels={'no28_52':['№28','List selection, singleton subsets and indexed deletion / CPython WASI']}
controls=[('\\4\\{}0++++⁄4⁄⎙⏱','4'),('\\n\\{}0++0+++ᐩ⁄n⁄⎙⏱','5'),('\\1\\{}0+\n\\H\\{}“H”!⁄H⁄Ⓧ⁄1⁄⁄H⁄⎙⎙','HH'),(lists('Hello!'),'Hello!')]
controls.append(('\\i\\{}0+\\x\\{}“a”!⁄x⁄Ⓧ⁄i⁄⁄x⁄\\t\\{}𝍌⁄i⁄⁄x⁄⁄t⁄𝍌⁄i⁄⁄x⁄⁄t⁄＋⁄t⁄⎙','aa'))
negative='⁄missing⁄⎙'
def register(reg):reg('no28_52','python',['-B','/tools/sun56052f/run.py'],controls,'esolangs.org/wiki/№28')
