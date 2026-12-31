def cflatminus(s):
 assert "'" not in s and s.endswith('\n')
 return ''.join("output('"+line+"')output(char(10))" for line in s[:-1].split('\n'))+'\n'
wrap={'cflatminus':cflatminus}
labels={'cflatminus':['C flat --','Function and list evaluator / Python WASI']}
def register(reg):
 reg('cflatminus','python',['-B','/tools/orbit19e/main.py'],[
 ("""setvar("twice",function(list("x"),"mul(getvar('x'),2)"))output(twice(21))""",'42'),
 ("""output(index(1,setindex(1,9,list(1,2,3))))output(char(list(65,66)))""",'9AB'),
 ("""if(less(2,3),function(list(),"output(7)"),function(list(),"output(8)"))""",'7'),
 ("""output(substring("hello",1,3))output(find("a",split("x:a",":")))""",'ell1'),
 (cflatminus('A "quoted" literal\nB\n'),'A "quoted" literal\nB\n')
 ],'esolangs.org/w/index.php?title=C_flat_--&oldid=204489')
