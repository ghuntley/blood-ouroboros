from json import dumps
def muscript(s):
 return '@examples.hello{E[main];F main:()->i32!{io}={c(print,'+dumps(s,ensure_ascii=False)+');0};}\n'
wrap={'muscript':muscript}
labels={'muscript':['muScript','muscript-lang/mu']}
def register(reg):
 reg('muscript',"teamrusthl",[],[('@examples.json{T Json=Null|Bool(b)|Num(f64)|Str(s)|Arr(Json[])|Obj({s:Json});F main:()->i32!{io}=m(c(parse,"{\\"mu\\":1}")){Ok(j)=>{c(println,c(stringify,j));0};Er(e)=>{c(println,e);1};};}\n', '{"mu":1.0}\n'), ('@examples.hello{E[main];F main:()->i32!{io}={c(print,"Hi");0};}', 'Hi'), ('@examples.hello{E[main];F main:()->i32!{io}={c(print,"a\\nb");0};}', 'a\nb')],'github.com/muscript-lang/mu')
