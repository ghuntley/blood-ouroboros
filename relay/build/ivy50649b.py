import json
def lite(s):return 'function main(){printf("%s",'+json.dumps(s)+');}'
def oper(s):return 'Select: '+json.dumps(s)
wrap={'litec506':lite,'operon506':oper}
data={
'litec506':('Lite-C','Zorro function entry, typed scalar arithmetic, formatted output and loops','zorro-project.com/manual/en/dlls.htm',[
 ('function main(){var x=8.5; printf("%.1f",x*2);}','17.0'),
 ('function main(){int n=4; while(n>0){printf("%i",n); n=n-1;}}','4321'),
 ('function main(){string s="one"; int i=4; printf("%s%i",s,2+i*10);}','one42'),(lite('a"b'),'a"b')],'function main(){int i="str";}'),
'operon506':('operon','JSON input, references, bindings and Select expression evaluation','github.com/operon-io/operon-lang/tree/f9ee94b8d85dcec6fb9c379b6fda3c06c527f6f7',[
 ('$: {"x":7}; Select: $.x*6','42'),('Let $a: "value"; Select: $a+"!"','value!'),('Select: 3+2*4=11','true'),(oper('abc\n'),'abc\n')],'Select: $none')}
labels={k:[v[0],v[1]+' / CPython WASI'] for k,v in data.items()}
def register(reg):
 for k,(_,desc,ref,tests,bad) in data.items():reg(k,'python',['-B','/tools/ivy50649b/'+k+'.py'],tests,ref)
