from goteaml import line
from json import dumps
def vibeelang(s):return 'spill '+dumps(line(s),ensure_ascii=False)+'\n'
wrap={'vibeelang':vibeelang}
labels={'vibeelang':['Vibeelang','Kriyadm/Vibeelang']}
def register(reg):
 reg('vibeelang','python',['-B','/tools/pymuz20/vi.py'],[('let n cook = 6\nspill n * 7\n','42\n'),('spill "hello" + "!"\n','hello!\n'),(vibeelang('a"b\nq\n'),'a"b\nq\n')],'github.com/Kriyadm/Vibeelang')
