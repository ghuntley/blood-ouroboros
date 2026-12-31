import re
def sick(s):
    assert s.isascii()
    pieces=re.split(r'(["\x27\x5c\x00-\x1f])',s)
    return '10 '+':'.join('PRINT '+('CHR$ '+str(ord(x)) if i%2 else '"'+x+'"')+';' for i,x in enumerate(pieces) if x)+'\n'
def lsf(s):
    assert s.endswith('\n')
    if "'" not in s and '\n' not in s[:-1]:
        return "?out='"+s[:-1]+"';\n"
    return '?out="'+s[:-1].replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')+'";\n'
wrap={'sickbay':sick,'lumerical':lsf}
labels={'sickbay':['SICKBAY','SICKBAY 1.0 subset / CPython WASI'],
'lumerical':['Lumerical Script','Lumerical string expressions / CPython WASI']}
def register(reg):
    reg('sickbay','python',['-B','/tools/orbit47a/sick.py'],[
      ('1 LET A%=3\n(10+A%) END\n10 PRINT A%;:LET A%=(A%-1):GOTO 10\n','321'),
      ('30 PRINT "A";:RETURN\n10 PROLONG 30:GOSUB 30\n20 PRINT "B";:END\n40 PRINT "C"\n','ABC\n'),
      ('5 LET N%(0)=65:PRINT CHR$ N%;:PRINT (9/0)\n','A0\n'),
      (sick('Hi "a"\n'),'Hi "a"\n')],'esolangs.org/wiki/SICKBAY')
    reg('lumerical','python',['-B','/tools/orbit47a/lsf.py'],[
      ('?out="one"+endl+"two";','one\ntwo\n'),
      ("word='Hello';?upper(word)+lower(word);",'HELLOhello\n'),
      ('s="aBc";?replacestring(s,"B","xx");','axxc\n'),
      (lsf('It\'s "fine"\\\n'),'It\'s "fine"\\\n')],'optics.synopsys.com/hc/en-us/articles/360034410394--quote-character-Script-operator')
