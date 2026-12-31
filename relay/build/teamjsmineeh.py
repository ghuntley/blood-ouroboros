def say(s):
 assert s.endswith('\n') and not any(c in s for c in ['\r','\u2028','\u2029'])
 return ''.join('Create a text called v with value "'+x+'"\nSay v\n' for x in s[:-1].split('\n'))
wrap={'flowshreya':say}
labels={'flowshreya':['FlowScript (Shreya Sriram)','FlowScript browser interpreter / QuickJS']}
tests=[('Create a number called x with value 6\nSay x times 7','42\n'),('Create a text called name with value "Ada"\nSay "Hello " plus name','Hello Ada\n')]
def register(reg):
 reg('flowshreya','qjs',['--std','--script','/tools/teamjsmineeh-flowshreya.js'],tests,'github.com/Shreya12125/Flowscript/tree/8926d556bbe3ddad310b0e67342c4e9cb4bacbe0')
