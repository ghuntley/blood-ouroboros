import json,re
def encode(s):
    assert s.endswith('\n') and not re.search(r'\$\{\w+\}',s)
    return 'function main() { Konsol:Log('+json.dumps(s[:-1],ensure_ascii=False)+'); }\n'
wrap={'konsolscript':encode}
labels={'konsolscript':['KonsolScript','KonsolScript function, array and control-flow subset / CPython WASI']}
tests=[
 ('function f(Number n):Number {Var:Number i;Var:Number x=1;for(i=1;i<=n;i++){x=x*i;}return x;}function main(){Konsol:Print(f(5));}','120\n'),
 ('function main(){Array:New x[3]:Boolean; x[1]=true;if(x[1]){Konsol:Log("yes");}else{Konsol:Log("no");}}','yes\n'),
 ('function main(){Var:Number x=2;while(x>0){Konsol:Print("x=${x}");x=x-1;}}','x=2\nx=1\n'),
 ('function main(){Var:String x="Hi";Var:String y=x;Konsol:Log(y)}','Hi\n'),
 ('function f(Number n):Number{if(n==0){return 1;}else{return n*f(n-1);}}function main(){Konsol:Print(f(4));}','24\n'),
 (encode('a"\n\\b\n'),'a"\n\\b\n')]
def register(reg):
    reg('konsolscript','python',['-B','/tools/comet28c/konsolscript.py'],tests,'rosettacode.org/w/index.php?title=100_doors&oldid=423484')
bad=['function main(){Var:Boolean b=2;}','function main(){Array:New n[2]:Number;n[2]=0;}','function main(){Konsol:Run("x");}']
payload='^"$&\\\n'
