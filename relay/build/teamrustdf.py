def cedar(s):
 # Use Cedar Unicode escapes for bytes also special to the outer SymboScript literal.
 return '"'+s.replace('\\',r'\u{5c}').replace("'",r'\u{27}').replace('"',r'\"').replace('\n',r'\u{a}').replace('\r',r'\u{d}').replace('\t',r'\u{9}')+'"\n'
wrap={'cedar':cedar}
labels={'cedar':['Cedar','cedar-policy']}
def register(reg):
 reg('cedar','teamrustdf',[],[('6*7','42'),('if 3 < 4 then "yes" else "no"','yes'),(r'"\u{27}a\u{a}\u{5c}"',"'a\n\\")],'github.com/cedar-policy/cedar')
