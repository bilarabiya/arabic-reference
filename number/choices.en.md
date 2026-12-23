**Which digits are more correct?** Both are in use. The Maghreb writes 123 and most of the Mashriq writes ١٢٣, and every country has newspapers and sites that do the opposite. We take [the habit of the country](/en/reference/number/#num-country) from Unicode's data and let the reader change it.

**The Arabic comma among digits.** Some people write ١،٢٣٤ with ، in place of ٬ because it is on the keyboard. Our reader treats it like the Latin comma: thousands in Egypt, decimals in Morocco.

**A decimal comma in the Mashriq.** Someone who writes ١٢,٥ in Egypt most likely means twelve and a half. Our reader refuses it and does not guess, because a wrong price is worse than asking again.

**Tanween on the counted word.** Unicode's data writes يومًا and we write يوما. Our checker accepts both.

**Slashes in a date.** Typed plainly, ٥/١/٢٠٢٦ puts the day on the left, so someone reading from the right meets the year first. Unicode's data adds a hidden direction mark after the day and the month, which gives ⁧٥‏/١‏/٢٠٢٦⁩. Take the date from the program as it is.

**Two month names together.** Many newspapers write كانون الثاني/يناير. That suits a text read across the whole Arab world.
