import re
def flogscript(s):
 return ' '.join((str(ord(p))+'"P.' if p in '{}' else '{'+p+'}P.') for p in re.split(r'([{}])',s) if p)+'\n'
wrap={'flogscript':flogscript}
labels={'flogscript':['FlogScript','Local Scheme / BiwaScheme']}
def register(reg):
 reg('flogscript','qjs',['--std','--script','/tools/schemetwentyfive/flogscript.js'],[
 ('[1 2 3] {2 * P,} /','2\n4\n6\n'),('[1 2 3] {+} * P,','6\n'),
 ('[2 3 4] {)} % { * } * P.','60'),('65"P. 66"P,','AB\n'),
 ('{7 *}mul: 6 mul~P.','42')],
 'esolangs.org/wiki/FlogScript')
