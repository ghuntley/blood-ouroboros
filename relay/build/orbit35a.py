"""BeerLang uses a declaration line followed by count loops or output statements."""
def beerlang(s):
 assert s.isascii() and '\r' not in s and '\0' not in s
 return 'p="%" d="$"\n;'+s.translate({37:'%p',36:'%d',10:r'\n',59:r'\;',92:r'\\'})+'\n:\n'
wrap={'beerlang':beerlang}
labels={'beerlang':['BeerLang','Local count-loop evaluator / CPython WASI']}
def register(reg):
 reg('beerlang','python',['-B','/tools/orbit35a/beer.py'],[
 ('b="bottle"\n3 1 i\n%i %b(s)\\n\n;done\n:', '3 bottle(s)\n2 bottle(s)\n1 bottle(s)\ndone'),
 ('n=5\n1 3 i\n%{n+i}\\;\n:', '6;7;8;'),
 ('a="Go" b="al"\n;%a$b\\n\nx=41\n;\u0024{x+1}\n:', 'Goal\n42'),
 ('k=3\n2 2 i\n%{k-i}\n:', '1'),
 (beerlang('a;%z\n$\\n'), 'a;%z\n$\\n')],'esolangs.org/w/index.php?title=BeerLang&oldid=191783')
bad=['a=1\n;%b\n:','a=1\n;hi','a=1\n3 1 bad\nhello\n:']
payload=' abc\\n\t%p$d$;!\n\\'
