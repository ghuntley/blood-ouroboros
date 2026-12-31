import re
def rrreplace(s):
 assert '\n' not in s and '\r' not in s
 return '='+re.sub(r'[{}:]',lambda m:{'{':'{(}','}':'{)}',':':'{:}'}[m[0]],s)
wrap={'rrreplace':rrreplace}
labels={'rrreplace':['rrreplace','Local Scheme / BiwaScheme']}
def register(reg):
 reg('rrreplace','qjs',['--std','--script','/tools/schemetwenty/rrreplace.js'],[
 ('double={$0}{$0}\n={@double:abc}','abcabc'),
 ('={^aaaaxbbab:axb:x}','aaxab'),
 ('={*{#a_b.c_d:_.}}','3'),
 ('tail={?{$0}:!{@tail:{~{$0}:::1}}:done}\n={@tail:abc}','!!!done'),
 ('f={$0}{$2}{$1}\n={&@f:1:2:3}','132')],
 'esolangs.org/wiki/Rrreplace')
