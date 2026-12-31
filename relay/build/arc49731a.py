import json,re
def english(s):
 assert '\n' not in s and '\r' not in s
 return 'Print the following to console: '+s+'\n'
def dotlang(s):
 assert '`' not in s and '\n' not in s
 return '•#`'+s+'`#'
def ccalled(s):
 return 'char[] main(): '+json.dumps(s)+';'
def ifthen(s):
 return 'If(True) Then Do All The Things Below{\n    Print '+json.dumps(s)+' to the Console;\n}'
def viet(s):
 return 'In '+json.dumps(s)+' mà không có dòng mới.'
def inter(s):
 assert s.isascii() and '\0' not in s
 return ''.join(str(ord(t))+'!' if t in ('"','\r','\n') else '"'+t+'"{!l}' for t in re.findall(r'[^"\n\r]+|["\r\n]',s))
wrap=dict(englishstar31=english,dotlang31=dotlang,ccalled31=ccalled,ifthen31=ifthen,viet31=viet,interrobang31=inter)
labels={
'englishstar31':['English*','Multiply and print sentence evaluator / CPython WASI'],
'dotlang31':['Dotlang','Grid, directional traversal and typed tests / CPython WASI'],
'ccalled31':['C()','Pure integer expression functions and character-array returns / CPython WASI'],
'ifthen31':['Ifthen','Conditional blocks with decidable predicates / CPython WASI'],
'viet31':['Tiếng Việt','Vietnamese arithmetic, scalar formatting and output / CPython WASI'],
'interrobang31':['Interrobang','Tape, arithmetic, loops and reverse literals / CPython WASI']}
tests={
'englishstar31':[('Multiply 7 and 6 Print the following: apples','42 apples'),('Multiply 5 and 9','45'),(english('Hello!'),'Hello!')],
'dotlang31':[('•#32#','32'),('•#7v\n   #','7'),('•#23:#',''),('•#5?#','5'),(dotlang('ok'),'ok')],
'ccalled31':[('int add(int x, int y): x + y;\nint main(): add(3,4);','7'),('int twice(int x): x * 2;\nint main(): twice(twice(11));','44'),(ccalled('ab'),'ab')],
'ifthen31':[(ifthen('a').replace('True','4=4'),'a'),(ifthen('b').replace('True','3==2')+'\n'+ifthen('c'),'c'),(ifthen('x'),'x')],
'viet31':[('Gán 5 cho x.\nGán 3x+1 cho x.\nIn giá trị của x bằng một dòng mới.','16\n'),('Gán 6 cho x.\nGiảm x và sau đó in "a"\nIn "%1". Tất cả %1 ở đây sẽ được thay thế bằng x.','a5'),(viet('B'),'B')],
'interrobang31':[('3[r++l-]r:','6'),('"abc"{!l}','abc'),('65!++!','AC'),('0{!l}12+:','13'),('65l66r{!l}+:','AB1')]}
negative=dict(englishstar31='multiply 1 and 2',dotlang31='•#`oops',ccalled31='int main(): missing();',ifthen31='If(True) Then Do All The Things Below{',viet31='In giá trị của x bằng một dòng mới.',interrobang31='9{!')
versions=dict(englishstar31=105444,dotlang31=189699,ccalled31=154146,ifthen31=147928,viet31=151262,interrobang31=125776)
def register(reg):
 from urllib.parse import quote
 for k,(name,_) in labels.items():
  title=name.replace(' ','_')+('/Examples' if k=='viet31' else '')
  reg(k,'python',['-B','/tools/arc49731a/main.py',k],tests[k],'esolangs.org/w/index.php?title='+quote(title)+'&oldid='+str(versions[k]))
