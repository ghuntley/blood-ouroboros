from goteaml import line
def sawzall(s):
 t=line(s);q=chr(96)
 text=t.replace(q,q+' + "'+q+'" + '+q).replace('\n',q+' + "\\n" + '+q)
 return 'record_text: string = '+q+text+q+';\nemit stdout <- record_text;\n'
wrap={'sawzall':sawzall}
labels={'sawzall':['Sawzall','Original Sawzall file-table subset / WASI Python']}
def register(reg):
 reg('sawzall','python',['-B','/tools/atlas62c/sz.py'],[
 ('t: table collection of i: int file("/dev/stdout") format("[%d]", i);\nx := 1; while(x<=3){emit t <- x*x; x++;}\n','[1][4][9]'),
 ('a: int = 6; b := 7; emit stdout <- "answer=" + string(a*b);\n','answer=42\n'),
 ('a := "one"; emit stdout <- string(len(a+"two"));\n','6\n'),
 (sawzall('a"b\\n\nC\n'),'a"b\\n\nC\n')],'github.com/google/szl/tree/d737e63631ee12baf82fa45f3c33bf617f41b281')
