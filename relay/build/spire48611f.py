def source(s):
    assert s.endswith('\n') and 'Swiss' not in s and '\n' not in s[:-1]
    return 'Cheese Wensleydale(Swiss'+s[:-1]+'Swiss)Brie NoCheese\n'
wrap={'cheesepp':source}
labels={'cheesepp':['Cheese++','Glyn variables and repeat-until blocks / Python WASI']}
reject=('Cheese Wensleydale(Glyn(X))Brie NoCheese','undefined variable')
def register(reg):
    reg('cheesepp','python',['-B','/tools/spire48611f/main.py'],[
      ('Cheese Glyn(X(2))Brie Cheddar Wensleydale(Glyn(X)Swiss!Swiss)Brie Glyn(X=X-1) Brie Coleraine(Glyn(X = 0)) Brie NoCheese','2!\n1!\n'),
      ('Cheese Glyn(N(40))Brie Glyn(N=N+2)Brie Wensleydale(Glyn(N))Brie NoCheese','42\n'),
      (source('hi\n'),'hi\n')],'esolangs.org/w/index.php?title=Cheese%2B%2B&oldid=120270')
