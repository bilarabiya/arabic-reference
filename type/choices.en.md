**When should one press remove the whole letter?** In Vim, Neovim and bash, Backspace removes a letter with its marks. That makes sense in text you did not write. But Unicode itself mentions that Backspace may remove one code point while Delete removes a whole character, and most programs we tried work that way, so we follow it.

**A word with و before it.** A grammarian sees two words in وكتاب and a program sees one. We follow the program, because the writer sees one joined word.

**The Mac layout.** It has no لا key, so people type lam and then alef. This problem does not appear there.

**Input methods such as ibus.** The results here are without them. With fcitx5 the لا key reaches the program as two letters.

**A layout that sends two letters.** We tried making the key itself send lam and alef together. Qt understood it, but in Chromium, Firefox and GTK the key typed nothing. We do not recommend it.

**The terminal.** Its arrows move forward and back in the text, and do not always know right from left. We tested terminal editors with the arrow that moves forward, and did not judge its side. Sides belong to [the direction topic](/en/reference/direction/).
