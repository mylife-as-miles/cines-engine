import re
def sub(p,pairs):
    s=open(p).read()
    for a,b,n in pairs:
        assert s.count(a)==n,(p,a[:60],s.count(a)); s=s.replace(a,b)
    open(p,'w').write(s)
new="Text written for the film from what real coverage said before October 2026, with the real dates; no sentence is copied (the author, 22 Dec 2026)."
old="Text from real coverage published before October 2026, shown with its real date."
spec_a="Typeset article text built from real published coverage of the disappearance (published before October 2026, its real date shown), set as"
spec_b="Article text written for the film: each card says in new words what one real article published before October 2026 said, with its real date (the author, 22 Dec 2026: no real headline or sentence on screen), set as"
sub('design/SHOTPLAN_V2.md',[(old,new,1),(spec_a,spec_b,1),
 ("The articles are typeset from real published coverage with no masthead, logo or byline,","The articles are written for the film from real published coverage, in new words, with no masthead, logo or byline,",1),
 ("- The article text: which real published pieces (before October 2026, mentioning 9:44 p.m.) the author clears; articles.html cannot be finished without it.","- The article text: settled 22 Dec 2026. The author asked for the headlines to be reworded; all four cards now carry new words for the same facts.",1)])
sub('design/shotplan_v2.json',[(old,new,1),(spec_a,spec_b,1)])
sub('design/edit/cut_v2.json',[(old,new,1)])
sub('design/DECISIONS.md',[("The articles are typeset from real published text with no masthead, logo or byline, and every name, photo, username and search term is masked. The narration carries the attribution.",
 "**The headlines are reworded (the author, 22 Dec 2026: \"Yes, reword the headlines\"):** each card says in new words what one real article said, with that article's real date, no copied sentence and no quotation marks; the text under the headlines is reworded for the same reason. No masthead, logo or byline, and every name, photo, username and search term is masked. The narration carries the attribution. Limit, tested the same day: the new headlines match no page word for word, but a search on the facts the film itself tells (Utah, the age, the dates) still leads to her case. The description's links must not carry her name.",1)])
sub('gfx/articles.html',[("back to. Short excerpts of real coverage of the disappearance, published before October 2026 and quoted exactly\n// (gfx/data/articles.json, which records each excerpt's outlet, date and title words), typeset as plain article cards on",
 "back to. Each card says in new words what one real article published before October 2026 said, with its real date line\n// (gfx/data/articles.json, which records the article each card follows; no sentence is copied), typeset as plain cards on",1)])
s=open('gfx/data/README.md').read()
i=s.index('## Article excerpts'); j=s.index('Other files in this folder belong')
s=s[:i]+"""## Article cards (`articles.json`, used by `gfx/articles.html`)

Four cards written for the film. Each says in new words what one real article published before October 2026 said: the
same facts, the same date line, nothing added and no sentence copied, so a viewer cannot search a headline and land on a
page with her name (the author, 22 Dec 2026). The article behind each card is recorded with its outlet, date and title
words (a URL or title that holds a name is withheld). Names of the girl and her family and the town are tokens the page
draws as solid bars; nothing on screen names an outlet. The file's own note says what was left out.

"""+s[j:]
open('gfx/data/README.md','w').write(s)
