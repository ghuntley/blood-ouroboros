def lambdant(s):
 tag='~L'
 while tag in s:tag+='L'
 src=s.replace('\\','\\\\').replace("'",tag).replace('\n','\\n').replace('\r','\\r').replace('\t','\\t')
 return "@emit = [x: x]; &emit ('"+src+"'.replaceAll ('"+tag+"', String.fromCharCode 39))\n" 
wrap={'lambdant':lambdant}
labels={'lambdant':['Lambdant','lambdant 0.6.0 / QuickJS']}
def register(reg):
 reg('lambdant','qjs',['--std','--script','/tools/teamjsiljh-lambdant.js'],[('@first = [x y: x]; &first 42 9','42'),("@pick = [x: x ? 'yes' / 'no']; &pick 0",'no')],'www.npmjs.com/package/lambdant/v/0.6.0')
