def redarc(s):
 assert s.endswith('\n') and '"' not in s
 return 'print("'+s[:-1]+'")\n'
wrap={'redarc':redarc}
labels={'redarc':['Redarc','red-sakai/Redarc']}
def register(reg):
 reg('redarc','python',['-B','/tools/minered/run.py'],[('let score = 8 + 4\nprint("good", 42)\n','good 42.0\n'),('print("π")\nprint("ß")\n','π\nß\n'),(redarc('a\\z\nb\n'),'a\\z\nb\n')],'github.com/red-sakai/Redarc/tree/2a05afce4b3e5d55c026d38e8cc70540644ed282')
def genia_single(s):
 assert s.endswith('\n')
 body=s[:-1].encode('unicode_escape').decode('ascii').replace('"',r'\x22').replace("'",r'\x27')
 return "print('"+body+"');\n"
