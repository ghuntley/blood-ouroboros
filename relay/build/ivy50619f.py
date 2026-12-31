def enc(s):
 assert s.isascii() and s.endswith('\n') and '\nend\n' not in s
 return 'emit()=\n'+s+'end\nemit()\n'
wrap={'postprep19':enc}
labels={'postprep19':['Post-preprocessor','Object, conditional and recursive function macro expander / CPython WASI']}
controls=[('a=7\nb=a*6\nb','42\n'),('n=3\nloop()=\nn!=0=\nn\nn=n-1\nloop()\nend\nend\nloop()','3\n2\n1\n'),('square(x)=\ny=x*x\ny\nend\nsquare(9)','81\n'),(enc('hi\n'),'hi\n')]
reject='loop()=\nx=3'
def register(reg):reg('postprep19','python',['-B','/tools/ivy50619f/main.py'],controls,'esolangs.org/w/index.php?title=Post-preprocessor&oldid=67240')
