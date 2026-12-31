def mattie(s):
 assert not s.endswith(chr(92))
 return 'main <- ("" -> "'+s.replace('"',chr(92)+'"')+'")!\n'
wrap={'mattie':mattie}
labels={'mattie':['mattie','cofinalsubnets/mattie via BiwaScheme']}
def register(reg):
 reg('mattie','qjs',['--std','--script','/tools/schemethree/mattie.js'],[
  ('main <- ((. | "") -> "empty")!','empty'),
  ('main <- ($ & "" -> "done" "!")!','done!'),
  ('main <- ("" -> "one")! ("" -> "two")!','onetwo')],
  'github.com/cofinalsubnets/mattie/tree/752b3a726bc50b297e0f83cffbbf2ad55f38c5c5')
