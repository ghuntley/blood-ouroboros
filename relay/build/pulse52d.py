def dialogue(s):
 assert s.endswith('\n') and '!' not in s and '\n' not in s[:-1]
 return 'Alex:\nHello I am literally '+s[:-1]+'!\nAlex:\nSay my line!\n'
wrap={'dialogue':dialogue}
labels={'dialogue':['Dialogue','Original two speaker and casting subset / CPython WASI']}
controls=[('Alex:\nHello I am 5!\nJohn:\nHello you are 10!\nAlex:\nSay my line!','10\n'),('A:\nHello I am literally 007!\nB:\nnumber You!\nSay your line!','7\n'),(dialogue('Test words\n'),'Test words\n')]
negative='Alex:\nSay your line!'
def register(reg):
 reg('dialogue','python',['-B','/tools/pulse52d/run.py'],controls,'esolangs.org/wiki/Dialogue')
