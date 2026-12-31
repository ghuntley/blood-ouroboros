from json import dumps as q
def chef(ingredients,method):
 return 'Demo.\n\nIngredients.\n'+ingredients+'\n\nMethod.\n'+method+'\nPour contents of the mixing bowl into the baking dish.\n\nServes 1.\n\n'
def rock(s):
 assert s.endswith('\n') and '\n' not in s[:-1] and '\\' not in s
 return 'My heart says '+s+'Shout my heart'
wrap={
 'rockstar':rock,
 'datalog':lambda s:'+message('+q(s)+')\n?-message(X)',
 'samarium':lambda s:q(s[:-1])+'!;\n' if s.endswith('\n') else None,
}
rows=[
 ('lissp','Lissp','Hissp','hissp.readthedocs.io/',('(print (len "abc"))','3\n'),('((lambda (x) (sys..stdout.write (.upper x))) "hey")','HEY')),
 ('datalog','Datalog','pyDatalog','sites.google.com/site/pydatalog/',('+edge("a","b")\npath(X,Y) <= edge(X,Y)\n?-path("a",Y)','b'),('+p(3)\n+p(4)\n?-p(X)','34')),
 ('samarium','Samarium','Samarium','github.com/trag1c/Samarium',('"Hi"+"ya"!;','Hiya\n'),('x:"abc";x!;','abc\n')),
 ('rockstar','Rockstar','rockstar-py','codewithrockstar.com/',('Tommy is 3\nShout Tommy','3\n'),('My dream says Hi\nShout my dream','Hi\n')),
 ('chef','Chef','chef-lang','www.dangermouse.net/esoteric/chef.html',(chef('65 ml water','Put water into mixing bowl.'),'A'),(chef('3 g salt\n4 g rice','Put rice into mixing bowl.\nAdd salt to mixing bowl.'),'7')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,_,url,a,b in rows:reg(n,'python',['-B','/tools/pyhost/main.py',n],[a,b],url)
