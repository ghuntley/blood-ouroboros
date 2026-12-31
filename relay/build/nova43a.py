def pd(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and not any(c in s for c in ' ,;$')
 return graph(s[:-1].replace('\\','\\\\'),'')
def graph(msg,ops):
 nodes=['obj 0 0 loadbang','msg 0 30 '+msg]+(['obj 0 60 '+ops] if ops else [])+['obj 0 90 print -n']
 return '#N canvas 0 0 400 300 10;\n'+''.join('#X '+x+';\n' for x in nodes)+''.join(f'#X connect {i} 0 {i+1} 0;\n' for i in range(len(nodes)-1))
wrap={'puredata43':pd}
labels={'puredata43':['Pure Data','Local Pd control graph subset / CPython WASI']}
controls=[(graph('6','* 7'),'42\n'),(graph('13','mod 5'),'3\n'),(graph('5','+ 8'),'13\n'),(graph('7','sel 7'),'bang\n')]
def register(reg):reg('puredata43','python',['-B','/tools/nova43a/pd.py'],controls,'en.wikipedia.org/wiki/Pure_Data')
