import teamjsaf
def sasnumber(s):
 assert s.startswith('/-') and not any(c in s for c in ' \t\r')
 x=teamjsaf.Program('2'+s)
 x.target=s.target
 return x
def imba(s):return teamjsaf.imba(s).replace("console.log '/-'","console.log '2/-'",1)
wrap={'sasnumber':sasnumber,'imba':imba}
labels={'sasnumber':['NumberScript (Sas2k)','Sas2k/NumberScript']}
def register(reg):
 reg('sasnumber','python',['-B','/tools/teamesot/main.py'],[('^6*7','42\n'),('3v:hello 2v 2@v.1','hello\ne\n')],'github.com/Sas2k/NumberScript/tree/1ddcf8ada00edcb6e4bc6793bfffc1a7a982dda9')
