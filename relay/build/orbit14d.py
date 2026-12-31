from xml.sax.saxutils import escape
def xpml_ascii(s):
    raw=escape(s,{"'":"&apos;",'"':"&quot;",'\n':'&#10;','\r':'&#13;','\t':'&#9;'})
    return "<program><main><print literal='"+raw.encode('ascii','xmlcharrefreplace').decode()+"'/></main></program>\n"
def broadcast(weather,location):
    return """Wire.

Desk Anchor: Jo.
Weatherman: Lee.
Live Reporter: Pat.


Jo: Hello, and welcome to Wire! I am your host, Jo.
Jo: But first, to Lee, with the weather.

"""+''.join('Lee: '+line+'\n' for line in weather)+"""Lee: Back to you, Jo!

Jo: And now, to Pat at the scene.

Pat: I am currently in """+location+""" watching the story unfold!
Pat: Back to you, Jo!

Jo: Anyway, that's it for tonight, my name is Jo, and see you next time on Wire.
"""
def newswiki(s):
    assert s.endswith('\n') and '\n' not in s[:-1] and '"' not in s and s.isascii()
    return broadcast(['In Perth there is an unprecedented new weather phenomenon that was just recently discovered, and shall henceforth be known as a "'+s[:-1]+'"!'],'Perth')
wrap={'newswiki':newswiki,'xpml17':xpml_ascii}
labels={'newswiki':['NEWS','NEWS weather and scene sections / independent Python interpreter']}
def register(reg):
    initial=['The forecast for X is showing an average temperature of 6 degrees.','The forecast for Y is showing an average temperature of 7 degrees!']
    reg('newswiki','python',['-B','/tools/orbit14d/main.py'],[
        (broadcast(initial+["The forecast for Z is that it's going to be a lot hot that both X and Y combined!"],'Z'),'42\n'),
        (broadcast(initial+["The forecast for Z is that it's going to be as hot as X and Y combined!"],'Z'),'13\n'),
        (broadcast(initial+['Oh, I just got a correction, I was actually completely wrong about the temperature in Y. Sorry for that, folks!'],'Y'),'-7\n'),
        (newswiki('Hello, World!\n'),'Hello, World!\n')
    ],'esolangs.org/w/index.php?title=NEWS&oldid=200406')
