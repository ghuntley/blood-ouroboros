def amadeus_sl(s):
 assert s.endswith('\n') and '"' not in s
 return ''.join('out("'+line+'");\n' for line in s[:-1].split('\n'))
wrap={'amadeus_sl':amadeus_sl}
labels={'amadeus_sl':['Simple-Language (Amadeus)','The-Amadeus-Project/Simple-Language']}
def register(reg):
 reg('amadeus_sl','teamrustamsl',[],[('int x <- 6 * 7; out(x);','42\n'),('int x <- 7; if x == 7 { out("yes"); } else { out("no"); }','yes\n'),('str d <- "123"; d <- d + " 123"; out(d);','123 123\n'),(amadeus_sl('a\\bc\nxyz\n'),'a\\bc\nxyz\n')],'github.com/The-Amadeus-Project/Simple-Language')
def meraki(s):
 assert s.endswith('\n') and "'" not in s and 'mzQ2' not in s
 marker='mzQ2'+chr(92)
 text=s[:-1].replace('"',marker+'"')
 return "import 'IO'\nimport 'String'\nval x = String.replaceAll('"+text+"','"+marker+"','')\nIO.print(x)\n"
def nicolino(s):
 assert s.endswith('\n') and '"' not in s.replace(chr(92)+'"','') and not s.endswith('\\\n')
 return 'declare x = "'+s[:-1]+'"; N.main.print(x);\n'
