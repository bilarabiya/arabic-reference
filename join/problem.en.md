You write محمد in a picture, a video or a file, and it comes out as م ح م د, every letter alone and perhaps starting from the left. Or it comes out joined, with its vowel marks gone. Or you colour one letter and the word breaks there.

The reason is that text stores letters, not shapes. Meem is one code, but it is drawn in four shapes, and the program chooses between them by what comes before and after. Some shapes have to be merged, like لا, and marks have to land on their letter, not beside it.

Many libraries do this work for you, and words still break in predictable places: a program that did not use the library, or that cut the word into parts before handing it over, or that moved the letters apart after they were drawn.

These rules say which shape each letter takes and where each mark goes. With them comes a test font that lets a computer read which shape was drawn, so checking does not need an eye.
