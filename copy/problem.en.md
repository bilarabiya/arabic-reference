You copy السلام (peace) from a PDF file, paste it, and get السالم (the sound one). Or you copy a sentence and its words come out from the last to the first, or a letter comes out cut off from the next one by a space. The page in front of you looks fine.

The reason is that a PDF file stores how the page looks: this shape in this place. The reader puts the text back together, and most readers were written with a line in mind that starts at the left and has letters that do not join. This rebuilt text is what you copy, what searching inside the file looks through, what a screen reader speaks, and what websites index.

It can be fixed. We wrote a short reader that does only what these rules say, and it gave back [every line of the sound files](/en/reference/copy/results/) as it was written.

The rules have two parts: what is asked of the reader that takes text out, and what is asked of the program that writes the file. We started with PDF because that is where copying breaks.
