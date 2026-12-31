def implicit(s):
 assert '»' not in s
 return '«'+s+'»\n'
def corea(s):
 assert '¤' not in s
 return '"0CF¤"'+s.replace('"','¤')
wrap={'implicit':implicit,'corea':corea}
labels={'implicit':['Implicit','Ruby stack interpreter (subset)'],'corea':['Corea','Ruby field and stack interpreter (subset)']}
def register(reg):
 s='Hi"🐍\\\n'
 reg('implicit','ruby',['--disable-gems','/tools/rubyic/main.rb','implicit'],[(':6:7*','42'),('«foo»«bar»+','foobar'),('«foo»^','3'),(implicit(s),s)],'github.com/aaronryank/Implicit')
 reg('corea','ruby',['--disable-gems','/tools/rubyic/main.rb','corea'],[('abc"<@L;','cba'),('"\x60ha\x603x;','hahaha'),('x-x"42Fx"','42-42'),(corea(s),s)],'github.com/ConorOBrien-Foxx/Corea')
