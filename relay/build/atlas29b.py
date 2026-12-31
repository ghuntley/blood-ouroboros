def smarty(s):
 assert s.endswith('\n')
 return "{assign var=source value='"+s[:-1].replace('\\','\\\\').replace("'","\\'")+"'}{$source}\n"
wrap={'smarty':smarty}
labels={'smarty':['Smarty','Template assignments, modifiers and branches / QuickJS']}
tests={'smarty':[("{assign var=x value='aBc'}{$x|upper|cat:'!'}",'ABC!'),("{assign var=n value=12}{if $n gt 10}big{else}small{/if}",'big')]}
def register(reg):
 reg('smarty','qjs',['--std','--script','/tools/atlas29b-smarty.js'],tests['smarty'],'smarty-php.github.io/smarty/stable/designers/')
