from json import dumps
def lijsp(s):
 return dumps(["'",s],ensure_ascii=False,separators=(',',':'))+'\n'
wrap={'lijsp':lijsp}
labels={'lijsp':['Lijsp','lijsp 0.0.2 / QuickJS']}
def register(reg):
 reg('lijsp','qjs',['--std','--script','/tools/teamjsiljg-lijsp.js'],[('["-",50,["+",5,3]]','42'),('[{"sum":"+","diff":"-"},12,5]','{"sum":17,"diff":7}')],'www.npmjs.com/package/lijsp/v/0.0.2')
