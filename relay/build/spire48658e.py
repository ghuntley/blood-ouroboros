import json
def encode(s):
 assert '\r' not in s
 stamp=' --tommyaweosme 14:39, 7 January 2024\n'
 return 'user:n\nedit user talk:n to change 10 messages\n'+'grr why u do this n\n'.join(x+stamp for x in s.split('\n'))
wrap={'talkpages':encode}
labels={'talkpages':['Lol waht i cant edit talk pages','Wiki revision with PSTF literal output, username counters, arithmetic, number and character output, termination / CPython WASI']}
controls=[('user:x\nedit user talk:x to change 65 messages\ngrr why u do this x', 'A'), ('user:y\nedit user talk:y to change 12 messages\nedit user talk:y to remove 5 messages\ni hate u y', '7'), ('user:x\ni hate u x', '0')]
negative='i hate u unknown'
def register(reg):reg('talkpages',"python",["-B","/tools/spire48658e/main.py"],controls,'esolangs.org/w/index.php?title=Lol_waht_i_cant_edit_talk_pages&oldid=145166')
