import json
def quoted(s):
 assert s.endswith('\n')
 return json.dumps(s[:-1],ensure_ascii=False)
def ramen(s):return 'print('+quoted(s)+')\n'
def toygrass(s):return 'var payload = '+quoted(s)+'\nprintln(payload)\n'
wrap={'ramen':ramen,'toygrass':toygrass}
labels={'ramen':['RAMEN','DEVCODER100/ramen-lang'],'toygrass':['ToyLang (GrassTech)','HeavyNotFat/toylang']}
def register(reg):
 for n,a,b in [('ramen','print(6 * 7)','let a = 8\nprint(a + 9)'),('toygrass','println(6 * 7)','var a = 8\nprintln(a + 9)')]:
  t='a"b\nc\\d\n'
  reg(n,'python',['-B','/tools/pyqt2170c/'+n+'/run.py'],[(a+'\n','42\n'),(b+'\n','17\n'),(wrap[n](t),t)],'github.com/'+labels[n][1])

def compact_quill(s):
 assert s.endswith('\n') and '~Q2' not in s
 data=s[:-1]
 fixes=[]
 for i,t in enumerate(['\\'*64,'\\'*16,'\\'*4,'\\','"',"'"]):
  if t not in data:continue
  marker='~Q2'+str(i)+'_'
  data=data.replace(t,marker)
  fixes.append((marker,t.replace('\\','\\\\').encode().hex()))
 expr=json.dumps(data,ensure_ascii=False)
 for marker,h in fixes:
  expr='regex_replace("'+marker+'",'+expr+',hex_decode("'+h+'"))'
 return 'print('+expr+')\n'
