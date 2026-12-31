from goteaml import line
def dot(s):
 assert ')' not in s and '\n' not in line(s) and not line(s).endswith('"')
 return 'x = str.("'+line(s)+'")\nwriteln.(x)\n'
def bangla(s):
 t=repr(line(s)).replace(')',chr(92)+'x29').replace('true',chr(92)+'x74rue').replace('false',chr(92)+'x66alse')
 if t.endswith('"'):
  t="'"+t[1:-1].replace("'",chr(92)+"'")+"'"
 return 'dekhao '+t+'\n'
wrap={'dotob':dot,'banglasp':bangla}
labels={'dotob':['Dot (OatBred13)','OatBred13/Dot-interpreter'],'banglasp':['BanglaLang (Saptarshi Parial)','SaptarshiParial7/Banglalang']}
def register(reg):
 reg('dotob','python',['-B','/tools/goteamgi/d.py'],[('n = int.(42)\nwriteln.(n)','42\n'),(dot('hello world\n'),'hello world\n')],'github.com/OatBred13/Dot-interpreter')
 reg('banglasp','python',['-B','/tools/goteamgi/b.py'],[('barbar i 1 theke 3\ndekhao i * 2\nshesh','2\n4\n6\n'),('dhori n = 6\njodi n == 6\ndekhao n*7\nshesh','42\n')],'github.com/SaptarshiParial7/Banglalang')
