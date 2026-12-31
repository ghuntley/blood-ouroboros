def streamhazal(s):
 assert s.endswith('\n') and '"' not in s
 return 'print("'+s[:-1]+'");\n'
labels={'streamhazal':['StreamLang','hazalkoom/StreamLang']}
wrap={'streamhazal':streamhazal}
def register(reg):
 reg('streamhazal','python',['-B','/tools/pyqt2287a/streamrun.py'],[('print(6 * 7);','42\n'),('let x = 8; print(x + 9);','17\n'),(streamhazal("a'b\\c\n"),"a'b\\c\n")],'github.com/hazalkoom/StreamLang')
def sathi(s):
 assert s.endswith('\n')
 body=s[:-1].encode('unicode_escape').decode('ascii').replace("'",r'\x27').replace('"',r'\x22')
 return "sathi bhana '"+body+"'\n"
def compact_sathi(s):
 assert s.endswith('\n') and '~ZS' not in s
 t=s[:-1]
 edits=[]
 for n in (4096,512,64,8,1):
  key='~ZS'+str(n)+'~'
  if '\\'*n in t:
   t=t.replace('\\'*n,key)
   edits.append((key,n))
 body=t.encode('unicode_escape').decode('ascii').replace("'",r'\x27').replace('"',r'\x22')
 expr="'"+body+"'"
 for key,n in edits:
  expr+=f".replace('{key}',chr(92)*{n})"
 return 'sathi bhana '+expr+'\n'
