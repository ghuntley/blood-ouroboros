def rasel(s):
 assert chr(0) not in s
 return '<j-80@?:,"'+s.replace('"','"Y"').replace(chr(10),'"A"')+'"\n'
wrap={'rasel':rasel}
labels={'rasel':['RASEL','Nakilon/rasel']}
def register(reg):
 reg('rasel','ruby',['--disable-gems','/tools/rubyrd/buffered.rb'],[('96-.@','3 '),('"abc"2\\,,,@','abc'),('<j-80@?:,"hello"A','hello\n')],'github.com/Nakilon/rasel')
