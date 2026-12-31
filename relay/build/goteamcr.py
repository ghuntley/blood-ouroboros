from goteaml import line
from json import dumps
def huayan(s):
 assert "~BS~" not in s
 t=dumps(line(s).replace(chr(92),'~BS~'),ensure_ascii=False)
 return '导入 标准.文字 为 文字\n打印(文字.替换('+t+',"~BS~",'+dumps(chr(92))+'))\n'
wrap={'huayan':huayan}
labels={'huayan':['Huayan (华言)','Lsdwill/chinese_program_language']}
def register(reg):
 reg('huayan','goteamcrhuayan',[],[('打印(6*7)','42\n'),(huayan('abc\n'),'abc\n')],'github.com/Lsdwill/chinese_program_language')
