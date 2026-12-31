import json
def shanghai(s):
 assert s.endswith('\n')
 return '嘎讪胡：“'+json.dumps(s[:-1],ensure_ascii=True)[1:-1]+'”。\n'
def stardance(s):
 assert s.endswith('\n')
 return 'main { see('+json.dumps(s[:-1],ensure_ascii=False)+'); }\n'
wrap={'shanghai':shanghai,'stardance':stardance}
labels={'shanghai':['Shanghai','cabuliwallah/shanghai'],'stardance':['Star Dance','tianyumeng-lingmu/stardance']}
def register(reg):
 for n,a,b in [('shanghai','嘎讪胡：六乘七。','阿德是则赤佬。阿德毛估估是17。嘎讪胡：阿德。'),('stardance','main { see(6 * 7); }','main { int a = 8; see(a + 9); }')]:
  t='a"b\\c\nd\n'
  reg(n,'python',['-B','/tools/pyqt2416f/'+n+'run.py'],[(a+'\n','42\n'),(b+'\n','17\n'),(wrap[n](t),t)],'github.com/'+labels[n][1])
