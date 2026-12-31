def backshar(s):
 assert s.endswith('\n') and '"' not in s and '\n' not in s[:-1]
 return '("'+s[:-1]+'")=>[@]\n'
wrap={'backshar':backshar}
labels={'backshar':['Backshar','Threesodas']}
def register(reg):
 reg('backshar','python',['-B','/tools/lane63b/main.py'],[
 ('#[x]=>[6]\n#[y]=>[7]\n#[z]<=[x] *% [y]\n([z])=>[@]','42\n'),
 ('#[x]=>["4"]\n#[x]<=(int)\n("answer " ?% [x])=>[@]', 'answer 4\n'),
 ('(42 !# 42)=>[@]','True\n'),
 (backshar('hello\n'),'hello\n')
 ],'esolangs.org/w/index.php?title=Backshar&oldid=196675')
