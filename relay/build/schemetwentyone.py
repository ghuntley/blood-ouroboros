def cjam(s):
 return '"'+s.replace('\\','\\\\').replace('"','\\"')+'"\n'
wrap={'cjam':cjam}
labels={'cjam':['CJam','Local Scheme / BiwaScheme']}
def register(reg):
 reg('cjam','qjs',['--std','--script','/tools/schemetwentyone/cjam.js'],[
 ('6 {7*} ~','42'),('{7*}:F 6 F','{7*}42'),('4 2 3 * 7 - +','3'),
 ('[1 2 3 "foo"],','4'),('"abc"2*"!" +' ,'abcabc!'),('5,_,','012345')],
 'cjam.readthedocs.io/en/latest/intro.html')
