def wumpus(s):
 assert s.isascii() and s.endswith('\n')
 return '"'+s[:-1].replace('"','"#34"').replace(chr(10),'"#10"')+'"rl&oN@\n'
wrap={'wumpus':wumpus}
labels={'wumpus':['Wumpus','m-ender/wumpus']}
def register(reg):
 reg('wumpus','ruby',['--disable-gems','/tools/rubyrf/main.rb'],[('6#7*O@','42'),('"abcd"l&o@','dcba'),(wumpus('a"b\n'),'a"b\n')],'github.com/m-ender/wumpus')
