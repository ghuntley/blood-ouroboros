def noira(s):
 assert s.endswith('\n') and not any(c in s[:-1] for c in '"\n\r\t')
 return 'noira 1\non start\n  show(screen, "'+s[:-1]+'")\n'
wrap={'noira':noira}
labels={'noira':['Noira','kynthesis/Noira 0.0.101']}
def register(reg):
 reg('noira','teamrustnoira',[],[('noira 1\non start\n  let n = 6 * 7\n  if n == 42\n    show(screen, "yes")\n','yes\n'),('noira 1\non tick\n  if sqrt(81) == 9\n    show(screen, "nine")\n','nine\n'),(noira('Hi! 世界\n'),'Hi! 世界\n')],'github.com/kynthesis/Noira')
def checkerlang(s):
 import json
 assert s.endswith('\n')
 t=json.dumps(s[:-1],ensure_ascii=False)[1:-1].replace('\\"',r'\x22').replace("'",r'\x27')
 return "println('"+t+"')\n"
