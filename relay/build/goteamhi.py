import re
def klisp(s):
 parts=["(char 34)" if x=='"' else "'"+x.replace(chr(92),chr(92)*2).replace("'",chr(92)+"'")+"'" for x in re.split('(")',s) if x]
 return "(print (+ "+' '.join(parts)+"))\n"
wrap={'klisp':klisp}
labels={'klisp':['Klisp','thesephist/vanta']}
def register(reg):
 reg('klisp','goteamhiklisp',[],[("(print (* 6 7))","42"),("(print (point 'A'))","65"),(klisp('a"b\nc\n'),'a"b\nc\n')],'github.com/thesephist/vanta')
