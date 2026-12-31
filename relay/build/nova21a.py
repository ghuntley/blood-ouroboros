def powerquerym(s):
 x=s.replace('#(', '#(#)(').replace('"','""').replace('\n','#(lf)').replace('\r','#(cr)').replace('\t','#(tab)')
 return 'let value = "'+x+'" in value\n'
def main(body):return 'public fn main(console: mut Console) { '+body+' }'
def adamant(s):
 x=s.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n').replace('\r','\\r').replace('\t','\\t')
 return main('console.write("'+x+'");')
wrap={'powerquerym':powerquerym,'adamant':adamant}
labels={'powerquerym':['PowerQuery M','Original let, list, each and text query evaluator / CPython WASI'],'adamant':['adamant','Original bootstrap subset with scalar control flow / CPython WASI']}
cases={'powerquerym':[('let x = {1..6}, squares = List.Transform(x, each _ * _) in Text.From(List.Sum(squares))','91'),('let tag = "id", data = {1, 3, 5} in Text.Combine(List.Transform(data, each tag & Text.From(_)), ",")','id1,id3,id5'),('let xs = List.Select({1..5}, each _ > 3) in if List.Count(xs) = 2 then Text.Upper("ok") else "failed"','OK'),(powerquerym('a " #(cr)\t\n'),'a " #(cr)\t\n')],
'adamant':[(main('var i: uint = 1; var n: uint = 0; while i < 7 { n += i; i += 1; } console.write_line(n.to_display_string());'),'21\n'),(main('let x: uint = 6*7; if x.remainder(3) == 0 { console.write("A"); } else { console.write("B"); } console.write_line(x.to_display_string());'),'A42\n'),(main('var i: uint = 0; loop { i += 1; if i > 3 => break; console.write(i.to_display_string()); }'),'123'),(adamant('x "\\b"\n'),'x "\\b"\n')]}
refs={'adamant':'github.com/adamant/adamant.tools.compiler.bootstrap/tree/400b508f9faa340abf68aa075d24aa8e7b3558a1','powerquerym':'learn.microsoft.com/en-us/powerquery-m/m-spec-introduction'}
def register(reg):
 for n in wrap:
  reg(n,'python',['-B','/tools/nova21a/'+n+'.py'],cases[n],refs[n])
