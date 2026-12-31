import json
def say(s):
 # Pike's array-string multiplication rejoins source lines.
 return 'int main() { string text = ({'+','.join(json.dumps(x,ensure_ascii=False) for x in s.split('\n'))+'}) * "\\n"; write("%s",text); return 0; }\n'
wrap={'pike':say}
labels={'pike':['Pike','Pike expression and main subset / QuickJS']}
tests=[('int main(){string s = "axbyc"; write("%s", (s / "x") * ":"); return 0;}','a:byc'),('int main(){int n=2+5*8;write("%d %d",n,sizeof(({"a","b","c"})));return 0;}','42 3'),('int main(){write("%s",replace("abc","b","QQ") * 2);return 0;}','aQQcaQQc')]
def register(reg):
 reg('pike','qjs',['--std','--script','/tools/teamjsmineehn-pike.js'],tests,'pike.lysator.liu.se/generated/manual/modref/ex/predef_3A_3A/_backtick_2A.html')
