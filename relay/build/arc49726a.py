D='__INSERT_TABLE__'
alphabet='0123456789abcdefX'
tmp='GHIJKLMNOPQRSTUVW'
def ft(s):return ''.join('%02X.'%ord(c) for c in s)
def xx(s):return s.encode().hex().upper()
def pm(s):return ''.join('put('+str(ord(c))+')\n' for c in s)
def table(s,k):
 if k=='filth26':return ft(s)
 if k=='ixux26':return xx(ft(s))
 return pm(s)
def filth(s):return D.join(map(ft,s.split(D)))+'#'
def ixux(s):return '?CLASS? @StartClass@\n    ?METHOD? @Init@\n        {ECHO} [2D6E] ['+D.join(map(xx,s.split(D)))+'] => [2F6465762F7374646F7574]\n'
def gauss(s):
 a,b=s[:-1].split(D)
 cmd='x="'+D+'";'
 for c,m in zip(alphabet,tmp):cmd+='x=strreplace(x,"'+c+'","'+m+'");'
 for c,m in zip(alphabet,tmp):cmd+='x=strreplace(x,"'+m+'","'+table(c,'ixux26')+'");'
 return cmd+'print "'+a.replace('\n',r'\n')+'";;print x;;print "'+b+'";'
def macmac(s):return D.join(map(pm,s.split(D)))
def sleep(s):
 a,b=s.replace('\n','|').split(D)
 cmd='$x = "'+D+'"; '
 for c,m in zip(alphabet,tmp):cmd+='$x = strrep($x, "'+c+'", "'+m+'"); '
 for c,m in zip(alphabet,tmp):cmd+='$x = strrep($x, "'+m+'", "'+pm(c).replace('\n','|')+'"); '
 return cmd+'print(strrep("'+a+'" . $x . "'+b+'", "|", chr(10)));\n'
def luci(s):
 assert "'" not in s and s.endswith('\n')
 return "PRIDE('"+s[:-1]+"')\n"
wrap={'lucifer26':luci,'sleep26':sleep,'macmac26':macmac,'gauss26':gauss,'ixux26':ixux,'filth26':filth}
labels={'filth26':['Filth','Data stack, hex literals, swap and NOR subset'],'ixux26':['Ixux','Init method, assignment, local byte variables, ECHO and CAT subset'],'gauss26':['Gauss','GAUSS scalar assignments, numeric expressions, string operations and print'],'macmac26':['Macmac','Nested functions, two stacks, integer ALU and storage subset'],'sleep26':['Sleep','Sleep scalar, string and character function subset'],'lucifer26':['LUCIFER','Shackled variables, modulo, gates, jumps and simple judges']}
refs={'filth26':'Filth&oldid=105236','ixux26':'Ixux&oldid=152609','gauss26':'docs.aptech.com/gauss/strreplace.html','macmac26':'Macmac&oldid=94832','sleep26':'sleep.dashnine.org/manual/strrep.html','lucifer26':'LUCIFER&oldid=176810'}
def program(body):
 return '?CLASS? @StartClass@\n    ?METHOD? @Init@\n        '+body.replace('\n','\n        ')+'\n'
std=' => [2F6465762F7374646F7574]'
tests={
 'filth26':[('41+..#','AA'),('4142:1..#','AB'),('4344$.;'.replace(';','#'),'C'),('BE+~.#','A')],
 'ixux26':[(program('{ECHO} [4869] [41]'+std),'Hi A\n'),(program('{ECHO} [2D6E] [4142] => [2F7573722F2E2E2F78]\n{CAT} [2F7573722F2E2E2F78] [2F7573722F2E2E2F78]'+std),'ABAB'),(program('{ECHO} [2D6E] [3938]'+std),'98')],
 'gauss26':[('s="Hi Bob"; print strreplace(s,"Bob","Ada");','Hi Ada\n'),('print (3 + 2);','5.0000000\n'),('x=7; print (x * 6);;','42.0000000')],
 'macmac26':[('put(add(60,5))','A'),('push1(21)\nput(mul(pop1(),4))','T'),('store(43)\nput(add(recall(),recall()))','V')],
 'sleep26':[('$x = "hi"; println(strrep($x, "i", "ello"));','hello\n'),('print(chr(65) . chr(66));','AB'),('$x = 3; print($x * 4);','12')],
 'lucifer26':[('GREED(SIN, 10)\nPRIDE(GLUTTONY(SIN, 4))','2\n'),('REPENT(1)\nPRIDE(0)\nGATE: 1\nPRIDE(7)','7\n'),('GREED(ZEN, 4)\nJUDGE ZEN == 4 { PRIDE(6) }\nWRATH()\nPRIDE(99)','6\n')]}
bad={'filth26':'41.:1','ixux26':program('{NOPE}'+std),'gauss26':'print undefined;','macmac26':'pop1()','sleep26':'print(bad());','lucifer26':'GREED(FAIL, 1)'}
def register(reg):
 for k,ref in refs.items():reg(k,'python',['-B','/tools/arc49726a.py',k],tests[k],('esolangs.org/w/index.php?title=' if 'oldid' in ref else '')+ref)
