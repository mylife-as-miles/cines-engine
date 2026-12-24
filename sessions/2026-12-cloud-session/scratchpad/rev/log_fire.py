from pathlib import Path
R = Path('/home/user/cines-engine/ai-film/princes-without-kingdoms')
def sub(path, old, new):
    p = R / path; t = p.read_text()
    assert t.count(old) == 1, (path, old[:60], t.count(old))
    p.write_text(t.replace(old, new))
for s in ('korvenia', 'solforiz', 'aethelgard', 'kwind15'):
    sub(f'prompts/refs/ENV_{s}.md', "The author has not yet said whether to keep it.",
        "The author, on seeing the four: \"Bro this are fire\". I read that as keeping it.")
D = 'design/DECISIONS.md'
A = "It does not appear in the Cinema Studio listing, which may be why those tools cannot reach it. The author can rename it in the Higgsfield app. |\n"
sub(D, A, A + "| 15 December | (on seeing the four environment stills) \"Bro this are fire\" | Read as keeping all four as the rooms' masters. My own notes on each stand in the take logs, and KWIND-15's nearer crop is there if wanted. |\n")
sub(D, "The author has not yet said which to keep. |", "The author on seeing them: \"Bro this are fire\", read as keeping all four. |")
sub('README.md', "The author has not yet said which to keep. Nothing else has been generated.",
    "The author on seeing them: \"Bro this are fire\", read as keeping all four. Nothing else has been generated.")
sub('prompts/README.md', "Waits for the author's word on which to keep", "The author on seeing them: \"Bro this are fire\"; kept")
sub('tools/worlds_sheet.py', "<li><strong>What I need from you:</strong> which to keep, and whether KWIND-15 is kept with its crop or made again.</li>",
    "<li><strong>You said: \"Bro this are fire\".</strong> I read that as keeping all four. Say so if KWIND-15 should be made again nearer.</li>")
print('ok')
