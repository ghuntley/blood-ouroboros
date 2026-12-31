import json
def quote(s):return json.dumps(s,ensure_ascii=False)
def dumbscript(s):
 return 'O|--< @--- data\nO|--<_IS_>--|O @--- zzz data '+quote(s)+'\n[blah_blah_blah] >>>> data\nN0-W41\n'
def main(body):
 return "estd_cfg : {operators : 1}\nestdl : estd.init estd_cfg;\nmain : estdl , {\n"+body+"\n}\nmain'\n"
def objectflux(s):
 return main("source : "+quote(s)+";\nprint source';")
wrap={'objectflux':objectflux,'dumbscript':dumbscript}
labels={'objectflux':['ObjectFlux','Sequential object and estd subset / QuickJS'],'dumbscript':['DumbScript','Scalar interpreter / QuickJS']}
tests={'objectflux':[(main("index : 5; index : index' + 3; print(\"sum: \", i2s index');"),'sum: 8'),(main("a : atoi \"21\"; b : a' - 3; print i2s b';"),'18')],
'dumbscript':[('O|--< 1+1=2 x\nx+y=x+y zzz 7 x\nx*y=x*y zzz 6 x\n[blah_blah_blah] >>>> x','42'),('O|--< <><><><> b\nx+y=x+y zzz 3 b\nx<<y=lshift zzz 2 b\n[blah_blah_blah] >>>> b','12')]}
def register(reg):
 for n,(name,_) in labels.items():reg(n,'qjs',['--std','--script','/tools/nova22a-'+n+'.js'],tests[n],'esolangs.org/wiki/'+name)
