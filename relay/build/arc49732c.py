
def encode(s):
 assert s.endswith('\n')
 return 'Start of road\nParking '+("'"+s[:-1].replace(chr(92),chr(92)*2).replace("'",r"\'").replace('"',r'\x22').replace('\n',r'\n')+"'")+'\nEnd of road\n'
def ex(s):return 'Start of road\n'+s+'\nEnd of road\n'
controls=[(ex("Path a 27\nPath b 15\nParking Area '{a+b}'"),'42\n'),(ex("Path a 4\nRider-path a 5\nParking Area '{a+a}'"),'10\n'),(ex("Path b 'hello'\nRider part c '!'\nParking Area '{b+c}'"),'hello!\n'),(encode('A\nB\n'),'A\nB\n')]
bad=[ex("Parking Area '{unknown}'"),'Parking hi']

wrap={'road32':encode}
labels={'road32':['⊗','Signs road syntax and Area arithmetic subset / CPython WASI']}
def register(reg):
 reg('road32','python',['-B','/tools/arc49732c/main.py'],controls,'esolangs.org/w/index.php?title=%E2%8A%97&oldid=205245')
