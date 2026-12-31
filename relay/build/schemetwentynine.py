def japi_match(s):
 assert s.isascii()
 pieces=s.split('"')
 calls=[]
 for i,p in enumerate(pieces):
  if i:calls.append("""print('"')""")
  if p:calls.append('print("'+p+'")')
 return 'main: _ -> '+(' then '.join(calls) or 'nil')+';;'
wrap={'japi_match':japi_match}
labels={'japi_match':['match (Japi)','Scheme pattern evaluator']}
def register(reg):
 reg('japi_match','qjs',['--std','--script','/tools/schemetwentynine/japi_match.js'],[
 ('sum: nil -> 0; x,xs -> x+sum(xs);; main: _ -> println(sum(1,2,3,4,nil));;','10\n'),
 ('fac: n: n = 0 -> 1; n -> n * fac(n - 1);; main: _ -> print(fac(5));;','120'),
 ('rev: nil -> nil; h,t -> rev(t) then print(h);; main: _ -> rev("abc");;','cba'),
 (japi_match('hi"there\n'),'hi"there\n')],
 'github.com/japi012/match')
