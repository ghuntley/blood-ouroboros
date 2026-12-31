import json
header='club:\nYuki-sama : boss\nMio-chan : writer\ndesu\nohayo\n'
def dwaifu(s):
 assert s.endswith('\n') and '\r' not in s and '\t' not in s
 # Avoid the interpreter's unconditional backslash-n decoding by
 # separating the two literal characters between successive writes.
 parts=s[:-1].split(r'\n')
 lines=[]
 for i,p in enumerate(parts):
  more=i<len(parts)-1
  lit=('n' if i else '')+p+('\\' if more else '')
  lines.append('write '+json.dumps(lit,ensure_ascii=False)+(' ...' if more else ''))
 return header+'\n'.join(lines)+'\n'
wrap={'dwaifu':dwaifu}
labels={'dwaifu':['dwaifu','dwadwaawddwa/dwaifu']}
def register(reg):
 reg('dwaifu','python',['-B','/tools/teameson/main.py'],[(header+'write "Konnichiwa, Senpai !"','Konnichiwa, Senpai !\n'),(header.replace('club:', 'club:\nSora-chan : counter')+'Sora <- 5\nSora++\nwrite Sora','6\n'),(dwaifu('a\\nb"c\nd\n'),'a\\nb"c\nd\n')],'github.com/dwadwaawddwa/dwaifu/tree/52b2baa0e68a325df41fc84492482a4ba2884fb0')
