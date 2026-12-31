import teamesov
def aurakira(s):
 assert "Z" not in s
 return 'cook(swap('+teamesov.aurakira(s.replace(chr(92),'Z'))[5:-2]+',"Z","\\\\"))\n'
