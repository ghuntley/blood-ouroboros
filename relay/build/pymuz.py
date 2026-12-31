from goteaml import line
from json import dumps
def vlbasic(s):return 'PRINT('+dumps(line(s),ensure_ascii=False)+')\n'
wrap={'vlbasic':vlbasic}
labels={'vlbasic':['VLbasic','VL07/VLbasic']}
def register(reg):
 reg('vlbasic','python',['-B','/tools/pymuz/vl.py'],[('CONST x=6\nPRINT(x*7)','42\n'),('PRINT("abc" * 2)','abcabc\n'),(vlbasic('a"b\nc\n'),'a"b\nc\n')],'github.com/VL07/VLbasic')
