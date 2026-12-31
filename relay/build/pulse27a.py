import json
def main(s):return 'main{'+s+'}\n'
def encode(s):
 q=json.dumps(s,ensure_ascii=False)[1:-1].replace(r'\"',r'\u005c\u0022')
 return main(r'System.out.print(\u0022'+q+r'\u0022);')
wrap={'jminus':encode}
labels={'jminus':['J--','Original scalar main subset / Python WASI']}
tests=[(main('int x=4;echo(x*7+1);'),'29\n'),(main('str s="ok";echo(s+s);'),'okok\n'),(main('int i=3;if(i^^4){echo(i);}'),'3\n')]
invalid=[main('str n=1;'), main('echo(bad);')]
def register(reg):reg('jminus','python',['-B','/tools/pulse27a/jminus.py'],tests,'esolangs.org/w/index.php?title=J--&oldid=75295')
