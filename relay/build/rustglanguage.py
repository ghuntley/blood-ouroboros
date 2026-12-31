def glanguage(s):
 assert s.endswith('\n')
 return '"'+s[:-1].replace('\\','\\\\').replace('"','\\"')+'";\n'
wrap={'glanguage':glanguage}
labels={'glanguage':['GLanguage','SirKrlos/GLanguage']}
def register(reg):
 reg('glanguage','rustglanguage',[],[
 ('00042; 000000000000123;\n','42\n123\n'),
 ('Null; "Hello"; Null; 340282366920938463463374607431768211455;\n','Hello\n340282366920938463463374607431768211455\n'),
 (glanguage('a"b\\c\n世界\n'),'a"b\\c\n世界\n')
 ],'github.com/SirKrlos/GLanguage')
