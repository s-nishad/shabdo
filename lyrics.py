"""One call and response per 4/4 bar; speaker cues also drive the artwork."""

TITLE = "বল দে, পল্টু!"
BPM = 120
BAR = 240 / BPM
# call, reply, beat of reply (zero-based), first speaker, second speaker
LINES = [
    ("একটা কথা", "বল তো!", 2, "red", "red"),
    ("বল!", "আরে, এটাই তো উত্তর!", 1, "blue", "red"),
    ("Say মানে?", "বল!", 2, "red", "blue"),
    ("Ball মানে?", "বল!", 2, "red", "blue"),
    ("Strength মানে?", "বল!", 2, "red", "blue"),
    ("তিনটেই", "বল?!", 2, "blue", "blue"),
    ("Fruit?", "ফল!", 2, "red", "blue"),
    ("Result?", "ফল!", 2, "red", "blue"),
    ("Team?", "দল!", 2, "red", "blue"),
    ("Round?", "গোল!", 2, "red", "blue"),
    ("Goal?", "গোল!", 2, "red", "blue"),
    ("এবার সব", "একসাথে!", 2, "both", "both"),
    ("বল্টু বলে,", "বল দে, পল্টু!", 1.5, "both", "red"),
    ("পল্টু বলে,", "বল!", 2, "both", "blue"),
    ("কী বলব?", "আগে ‘প্লিজ’ বল,", 1.5, "red", "blue"),
    ("তারপর", "পাবি বল!", 2, "blue", "blue"),
    ("প্লিজ!", "এই নে!", 2, "red", "blue"),
    ("বল্টু বলে,", "সরে দাঁড়া!", 1.5, "both", "red"),
    ("দেখ আমার", "গায়ের বল!", 2, "red", "red"),
    ("গোল গোল বল", "গড়গড়িয়ে…", 2, "both", "both"),
    ("নিজের গোলেই", "গো-ও-ওল!", 2, "both", "both"),
    ("খেলার ফল?", "এক–শূন্য!", 2, "blue", "red"),
    ("জিতল কোন দল?", "ওদের দল!", 2.5, "blue", "red"),
    ("ফলটা খেতে", "কেমন রে?", 2, "blue", "blue"),
    ("ফল খাইনি…", "বকা খেয়েছি!", 2, "red", "red"),
]
DURATION = len(LINES) * BAR + 1
