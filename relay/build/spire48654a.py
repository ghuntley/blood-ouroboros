import json,re
def bedtime(s):
 assert s.isascii()
 d={'"':'aaa aaaa a.',"'":'aaa aaaaaaaaa a.','\n':'aaaaaaaaaa a.','\t':'aaaaaaaaa a.','\r':'a aaa a.'}
 d['\n']='aaaaaaaaa bbbb. ccccc. dd. eee.'
 return ' '.join(d[t] if t in d else '"'+t+'"' for t in re.findall(r"""[^"'\t\r\n]+|["'\t\r\n]""",s))
def mindblow(s):
 chunks=['var [0]']
 for v in re.findall(r'[^"\n\r\x80-\U0010ffff]+|["\n\r\x80-\U0010ffff]',s):
  if not v.isascii() or v in ('"','\n','\r'):chunks.extend(('[0] = '+str(ord(v)),'putchar [0]'))
  else:chunks.append('print "'+v+'"')
 return '\n'.join(chunks)
def backslashes(s):
 assert 'Uix54Z' not in s
 return '\\Uix54Z\\aaa\\'+s.replace('/','//').replace('\\','/\\').replace('|','/|').replace('aaa','Uix54Z')
def wuht(s):
 parts=[]
 for v in re.findall('[^!\n\r]+|[!\n\r]',s):
  parts.append('Add some !'+format(ord(v),'x')+'!' if v in ('!','\n','\r') else 'Imma cut it into !'+v+'! SlIcES,')
 return decl+'\n'+operate+'@'.join(parts)+'°^°\n'+emit+'\n~]The End or something IDK[~'
def golfat(s):
 pieces=s.split('}')
 return ''.join(',ō{'+v+'},ō*5*55' for v in pieces[:-1])+'ō{'+pieces[-1]+'}'
def zhongwen(s):return '输出'+json.dumps(s,ensure_ascii=False)+'。'
decl='Look at this $a$ , its a string. Interested Intergral ?°^°'
operate='I want a sandwich,q mister $a$@'
emit="Jklmno seeeee, ok lets get to the point's we @ the RIFT must send $a$ {in∆°^°"
wrap={f.__name__:f for f in (mindblow,zhongwen,golfat,wuht,backslashes,bedtime)}
data={
'zhongwen':('中文',208231,'Chinese pseudocode variables and expressions',[('定义整型变量 I ，然后初始化为 12。\n将 I 减去 5。\n输出 I 的值。','7'),('定义整型变量 A 、 B 和 C。\n将 A 初始化为 4。\n将 B 初始化为 9。\n将 A+B 存储到 C 中。\n输出 C 的值。','13'),('输出"猫"。','猫')],'xyz'),
'golfat':('@',200362,'Gemdude46 prefix arithmetic and vector output',[('Ō+*236','12'),('?1ō*99ō*98','Q'),('ō*{ba}3','bababa'),(golfat('A}B\n'),'A}B\n')],'#'),
'wuht':('Wuht',208381,'Decaying variables, literal operations and codepoint append',[(wuht('ab!'),'ab!'),(decl+'\n'+operate+'Add some !41!@Add some !42!°^°\n'+emit,'AB'),(decl+'\n'+operate+'Imma cut it into !Yo! SlIcES,°^°\n'+(emit+'\n')*5,'YoYoYoYo')],'bad'),
'backslashes':('\\'*3,120094,'Single-rule repeated global string rewriting',[(r'\a\b\aa','bb'),(r'\aa\a\aaaaaa','a'),('x|comment|y/|','xy|')],'|oops'),
'mindblow':('Mindblow',185167,'Open cells, arithmetic, loops and Unicode output',[('var [0]\n[0] = 7 * 6\nout [0]','42'),('var [2]\n[2] = 3\nwhile [2] {\nout [2]\n[2] = [2] - 1\n}','321'),('var [1]\n[1] = 67\nputchar [1]','C')],'var bad'),
'bedtime':('Bedtime',115973,'Word-length opcodes and stack arithmetic',[('aa bbbb. ccc ddddd. z...','5'),('aaaaaa aaaaa a.','A'),('aa bbbb. ccc ddddd? z...','-1'),(bedtime('Hi"\n'),'Hi"\n')],'notclosed')}
labels={n:[a,d+' subset / CPython WASI'] for n,(a,r,d,t,b) in data.items()}
def register(reg):
 for n,(a,r,d,t,b) in data.items():
  reg(n,'python',['-B','/tools/spire48654a/'+n+'.py'],t,'esolangs.org/w/index.php?oldid='+str(r))
