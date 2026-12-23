You write +966 50 123 4567 after an Arabic word, and it is shown as 4567 123 50 966+. Or a sentence starts with an English name, and its full stop jumps to the front. Or C++ turns into ++C.

The reason is that a computer stores text as it is read, and arranges it for the eye when showing it. Arabic runs from the right and English from the left. Digits, full stops and brackets have no side of their own, so they take one from what is around them. Unicode's algorithm defines this order exactly, and most programs follow it.

But the algorithm does not know that these digits are one phone number, or that a sentence is Arabic even though it starts with an English word. The writer and the program know, and they have to say so.

These rules cover both: applying the order as it is defined, and protecting what must not change places. The tool above them shows what happens to your own sentence.
