def j255(s):
 assert s.endswith('\n')
 text=s[:-1].encode('unicode_escape').decode('ascii')
 for c in ['"', "'", '.', '^', '#', '-']:
  text=text.replace(c,'\\x%02x'%ord(c))
 return "string s.\ns = '"+text+"'.\nprintln s.\nend\n" 
wrap={'j255':j255}
labels={'j255':['J255','NewLandTV/J255_Language']}
def register(reg):
 reg('j255','python',['-B','/tools/teamesozg/main.py','-'],[('println Hello!.\nend\n','Hello!\n'),('int x.\nx = 39.\nx += 3.\nprintln x.\nend\n','42\n'),(j255('a"b.c\n'),'a"b.c\n')],'github.com/NewLandTV/J255_Language/tree/b3d217f95d13afd77f1c80ee897093a6a49d00dc')
