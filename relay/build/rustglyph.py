def glyph(s):
 assert s and s[0] not in ('"',"'") and s[-1] not in ('"',"'","\\")
 q='"' if '"' not in s else "'"
 if q in s:
  # Place the span containing double quotes in a single-quoted literal.
  i,j=s.index('"'),s.rindex('"')+1
  a,b,c=s[:i],s[i:j],s[j:]
  assert "'" not in b and a[-1] not in ("'",chr(92)) and c[0]!="'"
  return '@program(name="main")\n\ndef main():\n    return "' + a + '" + ' + "'" + b + "'" + ' + "' + c + '"\n'
 assert q not in s
 return '@program(name='+q+'main'+q+')\n\ndef main():\n    return '+q+s+q+'\n'
wrap={'glyph':glyph}
labels={'glyph':['Glyph','glyph-lang/glyph']}
def register(reg):
 reg('glyph','rustglyph',[],[
 ('@program(name="test")\n\ndef main():\n    return 6 * 7\n','42'),
 ('@program(name="calc")\n\ndef main():\n    let x = 10\n    let y = 5\n    return x + y\n','15'),
 (glyph('Hello\nworld\n'),'Hello\nworld\n')
 ],'github.com/glyph-lang/glyph')
