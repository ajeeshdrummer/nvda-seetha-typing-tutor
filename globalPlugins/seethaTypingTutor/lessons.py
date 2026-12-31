# -*- coding: utf-8 -*-
# AJ Typing Tutor - categories, exercises and scoring.
# Copyright (C) 2026 Ajeesh - https://www.ajkl.bar
# GNU General Public License version 2 or later.
#
# This module is plain Python with no NVDA imports, so it can be tested on its own.
#
# Structure: a category holds exercises, and an exercise builds a list of items.
# To add a category, add one entry to CATEGORIES. To add an exercise to a
# category, add one entry to that category's exercise list. Nothing else has to
# change, in this file or in the dialog.

import random
import re
import time
import zlib

from . import content

# An item is a (kind, text) pair.
# "say" items are spoken only, for example a row name or a story title.
# "type" items are spoken and then typed by the learner.
SAY = "say"
TYPE = "type"

# Every category offers this many exercises.
EXERCISE_COUNT = 50


def _say(text):
	return (SAY, text)


def _type(text):
	return (TYPE, text)


def _seed(*parts):
	"""A stable seed, the same in every run and on every machine."""
	return zlib.crc32("|".join(parts).encode("utf-8"))


def _chunks(characters, size, rng):
	"""Shuffle the characters and cut them into groups of this size."""
	pool = list(characters)
	rng.shuffle(pool)
	items = []
	for start in range(0, len(pool), size):
		group = pool[start:start + size]
		if group:
			items.append(_type("".join(group)))
	return items


# ---------------------------------------------------------------- letter rows

ROW_KEYS = {
	"firstrow": "qwertyuiop",
	"secondrow": "asdfghjkl;",
	"thirdrow": "zxcvbnm,.",
}

ROW_INTROS = {
	"firstrow": "First row, the top letters: q w e r t y u i o p",
	"secondrow": "Second row, the home letters: a s d f g h j k l",
	"thirdrow": "Third row, the bottom letters: z x c v b n m",
}

ROW_BASE = {
	"firstrow": (
		_type("qwer"), _type("tyui"), _type("op"),
		_type("qwerty"), _type("uiop"), _type("qwer tyui op"),
		_type("qwertyuiop"),
	),
	"secondrow": (
		_type("asdf"), _type("jkl;"), _type("asdf jkl;"),
		_type("fjfj"), _type("dkdk"), _type("slsl"), _type("a;a;"),
		_type("asdf jkl; asdf jkl;"),
	),
	"thirdrow": (
		_type("zxcv"), _type("bnm,"), _type("zxcv bnm,"),
		_type("vcvc"), _type("m,m,"), _type("zxcv bnm,. zxcv bnm,."),
	),
}

_LETTERS = (
	_say("Home row letters"),
	_type("a"), _type("s"), _type("d"), _type("f"),
	_type("j"), _type("k"), _type("l"),
	_say("Top row letters"),
	_type("e"), _type("r"), _type("u"), _type("i"), _type("o"),
	_type("q"), _type("w"), _type("t"), _type("y"), _type("p"),
	_say("Bottom row letters"),
	_type("z"), _type("x"), _type("c"), _type("v"),
	_type("b"), _type("n"), _type("m"),
	_say("Middle letters"),
	_type("g"), _type("h"),
	_say("Capital letters"),
	_type("A"), _type("S"), _type("D"), _type("F"),
	_type("J"), _type("K"), _type("L"),
)

_NUMBERS = (
	_type("45"), _type("678"), _type("90"),
	_type("1234"), _type("5678"), _type("9012"),
	_type("0123456789"),
	_type("123 456"), _type("7890 1234"),
	_type("11 22 33"), _type("2026"), _type("31 12 2026"),
	_type("100 200 300"), _type("5 10 15 20"),
)

_CAPITALS_BASE = (
	_say("Capital letters"),
	_type("ASDF"), _type("JKL"), _type("ASDF JKL"),
	_type("QWER"), _type("TYUI"), _type("OP"),
	_type("ZXCV"), _type("BNM"),
	_say("Capital names"),
	_type("Ravi"), _type("Meera"), _type("Kumar"),
)


# ---------------------------------------------------------------- builders
# A builder takes no arguments and returns the items of one exercise.

def _lettersExercise():
	return list(_LETTERS)


def _lettersVariant(variant):
	rng = random.Random(_seed("basic", "letters", str(variant)))
	items = [_say("Letters in a mixed order, drill %d" % variant)]
	items.extend(_chunks("abcdefghijklmnopqrstuvwxyz", 5, rng))
	return items


def _rowExercise(rowId, variant):
	if variant == 1:
		return [_say(ROW_INTROS[rowId])] + list(ROW_BASE[rowId])
	rng = random.Random(_seed("basic", rowId, str(variant)))
	items = [_say("%s drill %d" % (ROW_INTROS[rowId], variant))]
	items.extend(_chunks(ROW_KEYS[rowId], 4, rng))
	return items


def _numbersExercise(variant):
	if variant == 1:
		return list(_NUMBERS)
	rng = random.Random(_seed("basic", "numbers", str(variant)))
	items = [_say("Number drill %d" % variant)]
	for _ in range(8):
		size = rng.choice((2, 3, 4))
		items.append(_type("".join(rng.choice("0123456789") for _ in range(size))))
	return items


def _disorderedExercise(variant):
	"""Letters and numbers shuffled together, so the keys come out of order."""
	rng = random.Random(_seed("basic", "disordered", str(variant)))
	pool = list("abcdefghijklmnopqrstuvwxyz") + list("0123456789")
	rng.shuffle(pool)
	if variant == 1:
		items = [_say("Letters and numbers in any order")]
		items.extend(_type(character) for character in pool)
		return items
	items = [_say("Mixed drill %d" % variant)]
	for start in range(0, len(pool), 4):
		group = "".join(pool[start:start + 4])
		if group:
			items.append(_type(group))
	return items


def _capitalsExercise(variant):
	if variant == 1:
		return list(_CAPITALS_BASE)
	rng = random.Random(_seed("capitals", str(variant)))
	items = [_say("Capital drill %d" % variant)]
	letters = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
	rng.shuffle(letters)
	for start in range(0, 20, 4):
		items.append(_type("".join(letters[start:start + 4])))
	for name in rng.sample(content.NAMES, 2):
		items.append(_type(name))
	return items


def _commonWordsExercise(index):
	pool = content.COMMON_WORDS
	start = ((index - 1) * 7) % len(pool)
	items = [_say("Common words %d" % index)]
	for offset in range(10):
		items.append(_type(pool[(start + offset) % len(pool)]))
	return items


ADJECTIVES = (
	"small", "hot", "red", "green", "long", "short", "soft", "hard", "new", "old",
	"quiet", "warm", "cold", "light", "dark", "clean", "bright", "heavy", "empty", "fresh",
)

NOUNS = (
	"cat", "dog", "ball", "book", "pen", "table", "chair", "door", "window", "road",
	"bus", "tree", "lamp", "cup", "plate", "bag", "key", "phone", "letter", "garden",
	"market", "river", "school", "house", "water", "tea", "rice", "paper", "hand", "voice",
)

# Things a person can pick up, open, read or carry.
THINGS = (
	"book", "pen", "bag", "key", "phone", "letter", "cup", "plate", "ball", "paper",
	"box", "towel", "chair", "lamp", "basket", "card",
)

# Only verbs that take an object, so every generated line reads properly.
VERBS = (
	"open", "close", "read", "write", "carry", "find", "keep", "take", "bring", "watch",
	"wash", "hold", "move", "send", "clean", "type", "call", "turn", "lift", "count",
)

PLACES = (
	"gate", "road", "corner", "garden", "kitchen", "market", "river", "school",
	"window", "door", "table", "shop", "field", "station", "street", "wall",
)

FIRST_PERSON_CONTRACTIONS = ("don't", "can't", "won't", "didn't")
IT_CONTRACTIONS = ("it's", "that's")

LINE_TEMPLATES = (
	"the {adj} {thing}",
	"my {thing} is {adj}",
	"{verb} the {thing}",
	"a {adj} {thing}",
	"we {verb} the {thing}",
	"{thing} and {thing}",
	"the {thing} near the {place}",
	"{verb} it and {verb} it",
)

POOLS = {
	"adj": ADJECTIVES,
	"noun": NOUNS,
	"thing": THINGS,
	"verb": VERBS,
	"place": PLACES,
	"person": FIRST_PERSON_CONTRACTIONS,
	"it": IT_CONTRACTIONS,
}


def _fill(template, rng):
	"""Fill a template, never using the same word twice in one line."""
	used = {}
	pieces = []
	for piece in re.split(r"(\{\w+\})", template):
		match = re.fullmatch(r"\{(\w+)\}", piece)
		if not match:
			pieces.append(piece)
			continue
		key = match.group(1)
		pool = POOLS[key]
		taken = used.setdefault(key, [])
		choices = [word for word in pool if word not in taken]
		pick = rng.choice(choices or pool)
		taken.append(pick)
		pieces.append(pick)
	return "".join(pieces)


def _linesExercise(index):
	rng = random.Random(_seed("lines", str(index)))
	items = [_say("Short lines %d" % index)]
	for step in range(8):
		template = LINE_TEMPLATES[(index + step) % len(LINE_TEMPLATES)]
		items.append(_type(_fill(template, rng)))
	return items


def _sentenceExercise(index):
	pool = content.SENTENCES
	start = ((index - 1) * 7) % len(pool)
	items = [_say("Sentences %d" % index)]
	for offset in range(6):
		items.append(_type(pool[(start + offset) % len(pool)]))
	return items


def _paragraphExercise(index):
	pool = content.SENTENCES
	start = ((index - 1) * 2) % (len(pool) - 5)
	items = [_say("Paragraph %d" % index)]
	for offset in range(5):
		items.append(_type(pool[start + offset]))
	return items


PUNCTUATION_TEMPLATES = (
	"the {thing}, the {thing}.",
	"is the {thing} {adj}?",
	"stop! the {thing} is {adj}.",
	"first, {verb} the {thing}; then rest.",
	"I {person} {verb} it.",
	"(the {thing} and the {thing})",
	"well - the {thing} is {adj}.",
	"{verb} it: {adj} and {adj}.",
	"yes, no, maybe.",
	"the {thing}: {adj}, {adj} and {adj}.",
	"{it} the {thing}.",
	"wait, the {thing} is {adj}!",
)


def _punctuationExercise(index):
	rng = random.Random(_seed("punctuation", str(index)))
	items = [_say("Punctuation %d" % index)]
	for step in range(8):
		template = PUNCTUATION_TEMPLATES[(index + step) % len(PUNCTUATION_TEMPLATES)]
		items.append(_type(_fill(template, rng)))
	return items


SYMBOLS = (
	"!", "@", "#", "$", "%", "^", "&", "*", "(", ")", "-", "_",
	"=", "+", "[", "]", "{", "}", ";", ":", "'", '"', ",", ".",
	"<", ">", "/", "?", "|", "~",
)

LEFT_HAND_KEYS = "qwertasdfgzxcvb"
RIGHT_HAND_KEYS = "yuiophjkl;nm,."

DOMAINS = ("gmail.com", "yahoo.com", "outlook.com", "ajkl.bar", "example.com")
WEB_ENDINGS = ("in", "com", "org", "net")


def _numbersExercise(index):
	rng = random.Random(_seed("numbers", str(index)))
	items = [_say("Numbers %d" % index)]
	for step in range(8):
		kind = (index + step) % 5
		if kind == 0:
			line = "".join(str(rng.randrange(10)) for _ in range(4))
		elif kind == 1:
			line = "%02d %02d %d" % (rng.randrange(1, 32), rng.randrange(1, 13), rng.randrange(1980, 2030))
		elif kind == 2:
			line = "%d:%02d" % (rng.randrange(1, 13), rng.randrange(0, 60))
		elif kind == 3:
			line = "%d,%03d" % (rng.randrange(1, 99), rng.randrange(0, 1000))
		else:
			line = "%d.%02d" % (rng.randrange(0, 99), rng.randrange(0, 100))
		items.append(_type(line))
	return items


def _symbolsExercise(index):
	rng = random.Random(_seed("symbols", str(index)))
	items = [_say("Symbols %d" % index)]
	pool = list(SYMBOLS)
	rng.shuffle(pool)
	for start in range(0, 16, 4):
		items.append(_type(" ".join(pool[start:start + 4])))
	return items


def _namesExercise(index):
	rng = random.Random(_seed("names", str(index)))
	items = [_say("Names %d" % index)]
	pool = list(content.NAMES) + list(content.PLACE_NAMES)
	for name in rng.sample(pool, 6):
		items.append(_type(name))
	return items


def _longWordsExercise(index):
	rng = random.Random(_seed("longwords", str(index)))
	items = [_say("Long words %d" % index)]
	for word in rng.sample(content.LONG_WORDS, 8):
		items.append(_type(word))
	return items


def _oneHandExercise(handId, index):
	"""Every key of one hand only, so the other hand stays still."""
	keys = LEFT_HAND_KEYS if handId == "left" else RIGHT_HAND_KEYS
	name = "Left hand" if handId == "left" else "Right hand"
	rng = random.Random(_seed("onehand", handId, str(index)))
	items = [_say("%s drill %d" % (name, index))]
	for start in range(6):
		pool = list(keys)
		rng.shuffle(pool)
		items.append(_type("".join(pool[:4])))
	return items


def _emailExercise(index):
	rng = random.Random(_seed("email", str(index)))
	items = [_say("Email and web %d" % index)]
	for step in range(6):
		kind = (index + step) % 3
		first = rng.choice(content.NAMES).lower()
		second = rng.choice(content.NAMES).lower()
		domain = rng.choice(DOMAINS)
		if kind == 0:
			line = "%s.%s@%s" % (first, second, domain)
		elif kind == 1:
			line = "www.%s.%s" % (first, rng.choice(WEB_ENDINGS))
		else:
			line = "https://%s/%s" % (domain, first)
		items.append(_type(line))
	return items


def _mixedExercise(index):
	"""A little of everything: letters, numbers, symbols, words and a line."""
	rng = random.Random(_seed("mixed", str(index)))
	items = [_say("Mixed review %d" % index)]
	items.extend(_chunks("abcdefghijklmnopqrstuvwxyz", 5, rng)[:2])
	items.append(_type("".join(str(rng.randrange(10)) for _ in range(6))))
	for word in rng.sample(content.COMMON_WORDS, 3):
		items.append(_type(word))
	items.append(_type(" ".join(rng.choice(SYMBOLS) for _ in range(3))))
	items.append(_type(_fill(rng.choice(LINE_TEMPLATES), rng)))
	return items


LETTER_PATTERNS = (
	"alphabet",
	"reverse",
	"hands",
	"vowels",
	"digraphs",
	"samefinger",
)

DIGRAPHS = (
	"th", "ch", "sh", "wh", "ph", "ck", "ng", "ll", "ss", "ee",
	"oo", "ea", "ai", "oa", "ou", "ar", "er", "ir", "or", "ur",
)

SAME_FINGER_PAIRS = (
	"ed", "rf", "tg", "yh", "uj", "ik", "ol", "p;", "ws", "qa",
	"zx", "xc", "cv", "gb", "hn", "jm", "m,", "aq", "sw", "de",
)

HAND_PAIRS = tuple(zip("qwertasdfgzxcvb", "yuiophjkl;nm,."))

NUMBER_SLOTS = ("2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12", "15", "20", "25", "30")

POOLS["person"] = content.NAMES
POOLS["place"] = content.PLACE_NAMES
POOLS["day"] = content.STORY_DAYS
POOLS["month"] = content.MONTHS
POOLS["number"] = NUMBER_SLOTS
POOLS["food"] = content.STORY_FOODS


def _normalizeSlots(template):
	"""The story and dialogue templates use a few slot names of their own."""
	return (
		template
		.replace("{name2}", "{person}")
		.replace("{name}", "{person}")
		.replace("{place2}", "{place}")
	)


def _shortWordsExercise(index):
	pool = content.SHORT_WORDS
	start = ((index - 1) * 11) % len(pool)
	items = [_say("Short words %d" % index)]
	for offset in range(10):
		items.append(_type(pool[(start + offset) % len(pool)]))
	return items


def _letterDrillExercise(index):
	"""Six groups of letters, from a different pattern for each drill."""
	pattern = LETTER_PATTERNS[(index - 1) % len(LETTER_PATTERNS)]
	rng = random.Random(_seed("letterdrill", str(index)))
	items = [_say("Letter drill %d, %s" % (index, pattern))]
	alphabet = "abcdefghijklmnopqrstuvwxyz"
	if pattern == "alphabet":
		start = (index * 3) % len(alphabet)
		for step in range(6):
			group = "".join(alphabet[(start + step * 4 + i) % len(alphabet)] for i in range(4))
			items.append(_type(group))
	elif pattern == "reverse":
		reversedAlphabet = alphabet[::-1]
		start = (index * 3) % len(reversedAlphabet)
		for step in range(6):
			group = "".join(reversedAlphabet[(start + step * 4 + i) % len(reversedAlphabet)] for i in range(4))
			items.append(_type(group))
	elif pattern == "hands":
		pairs = list(HAND_PAIRS)
		rng.shuffle(pairs)
		for step in range(6):
			group = [pairs[(step * 3 + offset) % len(pairs)] for offset in range(3)]
			items.append(_type(" ".join(pair[0] + pair[1] for pair in group)))
	elif pattern == "vowels":
		for step in range(6):
			group = "".join(rng.choice("aeiou") for _ in range(5))
			items.append(_type(group))
	elif pattern == "digraphs":
		pool = list(DIGRAPHS)
		rng.shuffle(pool)
		for step in range(6):
			items.append(_type(" ".join(pool[step * 3:step * 3 + 3])))
	else:
		pool = list(SAME_FINGER_PAIRS)
		rng.shuffle(pool)
		for step in range(6):
			items.append(_type(" ".join(pool[step * 3:step * 3 + 3])))
	return items


def _endingsExercise(index):
	groupIndex = (index - 1) % len(content.ENDING_WORDS)
	ending, words = content.ENDING_WORDS[groupIndex]
	rng = random.Random(_seed("endings", str(index)))
	items = [_say("Words ending in %s, set %d" % (ending, index))]
	for word in rng.sample(words, min(8, len(words))):
		items.append(_type(word))
	return items


def _everydayExercise(index):
	pool = content.EVERYDAY_WORDS
	start = ((index - 1) * 7) % len(pool)
	items = [_say("Everyday words %d" % index)]
	for offset in range(10):
		items.append(_type(pool[(start + offset) % len(pool)]))
	return items


def _workExercise(index):
	pool = content.WORK_WORDS
	start = ((index - 1) * 9) % len(pool)
	items = [_say("Work words %d" % index)]
	for offset in range(10):
		items.append(_type(pool[(start + offset) % len(pool)]))
	return items


def _longSentencesExercise(index):
	pool = content.LONG_SENTENCES
	start = ((index - 1) * 3) % len(pool)
	items = [_say("Long sentences %d" % index)]
	for offset in range(3):
		items.append(_type(pool[(start + offset) % len(pool)]))
	return items


def _longParagraphExercise(index):
	pool = content.LONG_SENTENCES
	start = ((index - 1) * 2) % (len(pool) - 6)
	items = [_say("Long paragraph %d" % index)]
	for offset in range(6):
		items.append(_type(pool[start + offset]))
	return items


def _punctuationRunsExercise(index):
	pool = content.PUNCTUATED_LINES
	start = ((index - 1) * 5) % len(pool)
	items = [_say("Punctuation run %d" % index)]
	for offset in range(4):
		items.append(_type(pool[(start + offset) % len(pool)]))
	return items


CAPITAL_TEMPLATES = (
	"{person} and {person} went to {place} on {day}.",
	"On {day}, {person} met {person} at the {place} station.",
	"The meeting in {place} is on {day}, the {number} of {month}.",
	"{person} works in {place} and comes home every {day}.",
	"In {month}, {person} will travel from {place} to {place}.",
	"Every {day}, {person} walks past the {place} school.",
	"{person} and {person} will meet in {month} at {place}.",
	"The {place} office closes in {month}, so {person} will wait.",
)

CAPITAL_LINES = (
	"Kerala, Tamil Nadu and Karnataka are in the south of India.",
	"The train from Kochi to Chennai leaves on Monday morning.",
	"Mr Kumar and Mrs Nair came to the office on Friday.",
	"In December we go to Munnar for two days.",
	"The school in Kottayam opens in June and closes in April.",
	"Ravi, Meera and Anil work in the same office in Kochi.",
	"Every Monday, the team meets in the Thrissur office.",
	"The letter came from Delhi on Wednesday, not Tuesday.",
	"Kochi, Kottayam and Thrissur are all in Kerala.",
	"On Saturday, Anu and Rahul went to the market in Pala.",
	"The festival in Thrissur begins in May and ends in June.",
	"Mr Thomas lives in Kollam and works in Thiruvananthapuram.",
	"India, Nepal and Bhutan share a long border in the north.",
	"Mrs George teaches English at the school in Kumbanad.",
	"The train to Delhi leaves from Chennai on Sunday evening.",
	"In August, the office in Aluva closes for a week.",
)


def _capitalRunsExercise(index):
	rng = random.Random(_seed("capitalruns", str(index)))
	items = [_say("Capital run %d" % index)]
	for step in range(2):
		line = CAPITAL_LINES[(index * 2 + step) % len(CAPITAL_LINES)]
		items.append(_type(line))
	for step in range(2):
		template = CAPITAL_TEMPLATES[(index + step) % len(CAPITAL_TEMPLATES)]
		items.append(_type(_fill(template, rng)))
	return items


def _dialogueExercise(index):
	"""Four lines of talk between the same two people."""
	rng = random.Random(_seed("dialogue", str(index)))
	slots = _storySlots(rng)
	items = [_say("Dialogue %d" % index)]
	for step in range(4):
		line = content.DIALOGUE_LINES[(index * 3 + step) % len(content.DIALOGUE_LINES)]
		items.append(_type(line.format(**slots)))
	return items


def _storySlots(rng):
	"""One set of names, places and details, kept the same through a whole story."""
	names = rng.sample(content.NAMES, 2)
	places = rng.sample(content.PLACE_NAMES, 2)
	return {
		"name": names[0],
		"name2": names[1],
		"place": places[0],
		"place2": places[1],
		"day": rng.choice(content.STORY_DAYS),
		"food": rng.choice(content.STORY_FOODS),
	}


def _longStoryItems(themeIndex, variant):
	"""One long story: a themed set of lines with the same people all through."""
	title, templates = content.LONG_STORY_THEMES[themeIndex]
	rng = random.Random(_seed("longstory", str(themeIndex), str(variant)))
	slots = _storySlots(rng)
	items = [_say("%s, version %d" % (title, variant))]
	for template in templates:
		items.append(_type(template.format(**slots)))
	return items


def _storyItems(story):
	title, lines = story
	items = [_say(title)]
	items.extend(_type(line) for line in lines)
	return items


def _bind(builder, *arguments):
	"""Turn a builder that takes arguments into one that takes none."""
	return lambda: builder(*arguments)


# ---------------------------------------------------------------- what he hears
# Each family of exercises carries a short description and real finger guidance.
# The dialog speaks these in order when Start is pressed: category, exercise,
# description, fingers. A family with no meaningful placement says so instead of
# inventing one.

HOME_ROW = "Rest your fingers on A S D F and J K L semicolon, with both thumbs on the space bar."

FAMILY_INFO = {
	"letters": (
		"Single letters, starting from the home row and working outwards, then capital letters. "
		"One key at a time, so you can find each letter without looking.",
		HOME_ROW + " Reach for each letter with the finger nearest to it, then come back to the home row.",
	),
	"firstrow": (
		"Short groups of letters from the top row, then the whole row in one go.",
		HOME_ROW + " Keep the fingers on home and reach up to the top row with the nearest finger, "
		"then come straight back to home.",
	),
	"secondrow": (
		"Short groups of letters from the home row, then the whole row in one go.",
		HOME_ROW + " These letters are the home keys themselves, so type them without moving the hands at all.",
	),
	"thirdrow": (
		"Short groups of letters from the bottom row, then the whole row in one go.",
		HOME_ROW + " Keep the fingers on home and reach down to the bottom row with the nearest finger, "
		"then come straight back to home.",
	),
	"numbers": (
		"Groups of two to four digits from the number row.",
		"Reach up to the number row with the nearest finger and come back to home. The index fingers take "
		"4 5 and 6 7, the middle fingers take 3 and 8, the ring fingers take 2 and 9, and the little "
		"fingers take 1 and 0.",
	),
	"disordered": (
		"Letters and digits shuffled together, so the keys come at you out of order and you cannot "
		"follow a pattern.",
		HOME_ROW + " Reach for each letter or digit with the nearest finger and come back to home after "
		"every key.",
	),
	"capitals": (
		"Capital letters and names. Every capital needs Shift held down while the letter is typed.",
		HOME_ROW + " Hold Shift with the little finger of the hand that is not typing the letter, "
		"then let go of Shift before the next key.",
	),
	"commonwords": (
		"Ten common English words, typed one after another with a space between them.",
		HOME_ROW + " Press the space bar with the thumb of the hand that is not typing, and bring the "
		"fingers back to home after every word.",
	),
	"lines": (
		"Eight short lines of everyday English, so the fingers learn to move between keys.",
		HOME_ROW + " Press the space bar with the thumb opposite the hand that typed the last letter.",
	),
	"sentence": (
		"Six full sentences with capitals and full stops.",
		HOME_ROW + " Hold Shift with the little finger of the other hand for each capital letter.",
	),
	"paragraph": (
		"Five sentences in a row, so you keep typing for longer without a long pause.",
		HOME_ROW + " Keep the hands still and let the fingers do the reaching, and do not look at the keys.",
	),
	"punctuation": (
		"Lines with commas, full stops, question marks, exclamation marks, semicolons, colons, brackets "
		"and apostrophes.",
		HOME_ROW + " The little finger of the right hand takes the semicolon and the apostrophe. Hold Shift "
		"with the little finger of the other hand for the colon, the question mark and the exclamation mark.",
	),
	"story": (
		"A short story, one line at a time.",
		HOME_ROW + " Shift with the little finger of the other hand for capitals, and the full stop sits "
		"under the right ring finger.",
	),
	"numbers2": (
		"Dates, times, amounts with a comma, and decimals, all from the number row.",
		"Reach up to the number row with the nearest finger and come back to home. The index fingers take "
		"4 5 6 7, the middle fingers take 3 and 8, the ring fingers take 2 and 9, and the little fingers "
		"take 1 and 0. The comma and the full stop sit under the right hand.",
	),
	"symbols": (
		"Symbol keys that need Shift, four at a time.",
		"Hold Shift with the little finger of the hand that is not typing the symbol, and let go of Shift "
		"after each one so the next key is not shifted by mistake.",
	),
	"names": (
		"People's names and place names, each one starting with a capital letter.",
		HOME_ROW + " Hold Shift with the little finger of the other hand for each capital.",
	),
	"longwords": (
		"Eight longer English words, so the fingers learn to travel to the far keys and back.",
		HOME_ROW + " Let the fingers travel to the far keys and bring them back to home after every word.",
	),
	"left": (
		"Letters that only the left hand types, so the right hand can stay still.",
		"This exercise uses the left hand only: Q W E R T A S D F G Z X C V B. Keep the right hand resting "
		"on J K L semicolon and let the left fingers do all the work.",
	),
	"right": (
		"Letters that only the right hand types, so the left hand can stay still.",
		"This exercise uses the right hand only: Y U I O P H J K L semicolon N M comma and full stop. Keep "
		"the left hand resting on A S D F and let the right fingers do all the work.",
	),
	"email": (
		"Email and web addresses, with the at sign, dots and slashes.",
		HOME_ROW + " The at sign is Shift with the 2 key. The slash and the full stop are under the right hand.",
	),
	"mixed": (
		"A mix of letters, digits, symbols, common words and one generated line, all in the same exercise.",
		HOME_ROW + " Hold Shift with the little finger of the other hand whenever a symbol or a capital comes.",
	),
	"shortwords": (
		"Ten short words of three or four letters, so the hands learn the small movements first.",
		HOME_ROW + " These are short words, so keep the hands on home and let only the fingers move.",
	),
	"letterdrills": (
		"Groups of letters in a pattern: the alphabet in order, the alphabet backwards, one hand at a "
		"time, the vowels, common letter pairs such as th and sh, and keys typed by the same finger.",
		HOME_ROW + " Follow the pattern and come back to home after every group.",
	),
	"endings": (
		"Words that share an ending, such as reading, walking and talking, or kindness, darkness and "
		"softness. Eight words in each set.",
		HOME_ROW + " The ending is the same every time, so let the fingers learn it and keep the hands still.",
	),
	"everyday": (
		"Ten everyday words each time: the kitchen, the market, the family and the road.",
		HOME_ROW + " Press the space bar with the thumb of the hand that is not typing.",
	),
	"work": (
		"Ten work words each time: the office, the computer, the money and the paperwork.",
		HOME_ROW + " Press the space bar with the thumb of the hand that is not typing.",
	),
	"longsentences": (
		"Three long sentences, sixty to ninety characters each, so you keep going without a pause.",
		HOME_ROW + " Shift with the little finger of the other hand for capitals, and let the fingers travel "
		"and come back to home after each word.",
	),
	"longparagraph": (
		"Six long sentences in a row, the length of a short paragraph.",
		HOME_ROW + " Keep the hands still and the eyes off the keys, and let the fingers do the reaching.",
	),
	"punctruns": (
		"Four lines of heavy punctuation: quotation marks, commas, semicolons, colons, dashes and brackets.",
		HOME_ROW + " The little finger of the right hand takes the semicolon and the apostrophe. Hold Shift "
		"with the little finger of the other hand for the colon, the question mark, the quotation mark and "
		"the brackets.",
	),
	"capitalruns": (
		"Four lines full of capital letters: names of people, towns, days and months.",
		HOME_ROW + " Hold Shift with the little finger of the hand that is not typing the capital, and let go "
		"of Shift before the next letter.",
	),
	"dialogue": (
		"Four lines of people talking, with quotation marks and commas around what is said.",
		HOME_ROW + " The quotation mark is Shift with the apostrophe key, and the comma sits under the right "
		"middle finger.",
	),
	"longstory": (
		"A long story, six lines and three to five hundred characters, from one of ten themes.",
		HOME_ROW + " Shift with the little finger of the other hand for capitals, and keep the rhythm even "
		"from the first line to the last.",
	),
}

NO_FINGER_GUIDE = "There is no separate finger placement for this exercise."
NO_DESCRIPTION = "Practice for this exercise."


def _familyInfo(family):
	return FAMILY_INFO.get(family, (NO_DESCRIPTION, NO_FINGER_GUIDE))


def _basicExercises():
	exercises = [
		("letters", "Letters", _lettersExercise, "letters"),
		("firstrow", "First row", _bind(_rowExercise, "firstrow", 1), "firstrow"),
		("secondrow", "Second row", _bind(_rowExercise, "secondrow", 1), "secondrow"),
		("thirdrow", "Third row", _bind(_rowExercise, "thirdrow", 1), "thirdrow"),
		("numbers", "Numbers", _bind(_numbersExercise, 1), "numbers"),
		("disordered", "Disordered order", _bind(_disorderedExercise, 1), "disordered"),
	]
	for variant in range(2, 9):
		exercises.append(
			("letters-%d" % variant, "Letters %d" % variant, _bind(_lettersVariant, variant), "letters")
		)
	for rowId, label in (("firstrow", "First row"), ("secondrow", "Second row"), ("thirdrow", "Third row")):
		for variant in range(2, 9):
			exercises.append(
				("%s-%d" % (rowId, variant), "%s %d" % (label, variant),
					_bind(_rowExercise, rowId, variant), rowId)
			)
	for variant in range(2, 9):
		exercises.append(
			("numbers-%d" % variant, "Numbers %d" % variant, _bind(_numbersExercise, variant), "numbers")
		)
	for variant in range(2, 11):
		exercises.append(
			("disordered-%d" % variant, "Disordered order %d" % variant,
				_bind(_disorderedExercise, variant), "disordered")
		)
	return tuple(exercises)


def _capitalsExercises():
	exercises = [("capitals", "Capitals", _bind(_capitalsExercise, 1), "capitals")]
	for variant in range(2, EXERCISE_COUNT + 1):
		exercises.append(
			("capitals-%d" % variant, "Capitals %d" % variant,
				_bind(_capitalsExercise, variant), "capitals")
		)
	return tuple(exercises)


def _numberedExercises(prefix, label, builder, family):
	exercises = []
	for index in range(1, EXERCISE_COUNT + 1):
		exercises.append(
			("%s-%d" % (prefix, index), "%s %d" % (label, index), _bind(builder, index), family)
		)
	return tuple(exercises)


def _oneHandExercises():
	exercises = []
	for index in range(1, 26):
		exercises.append(
			("left-%d" % index, "Left hand %d" % index, _bind(_oneHandExercise, "left", index), "left")
		)
	for index in range(1, 26):
		exercises.append(
			("right-%d" % index, "Right hand %d" % index, _bind(_oneHandExercise, "right", index), "right")
		)
	return tuple(exercises)


def _storyExercises():
	"""One exercise per story, shortest first, named after its length band."""
	stories = sorted(content.STORIES, key=lambda story: (content.story_length(story), story[0]))
	exercises = []
	seen = {}
	for story in stories:
		band = content.story_band_label(content.story_length(story))
		seen[band] = seen.get(band, 0) + 1
		label = "%s, story %d" % (band, seen[band])
		exercises.append(("story-%d" % (len(exercises) + 1), label, _bind(_storyItems, story), "story"))
	return tuple(exercises)


def _longStoryExercises():
	"""Five versions of each of the ten long story themes."""
	exercises = []
	for themeIndex, (title, templates) in enumerate(content.LONG_STORY_THEMES):
		for variant in range(1, 6):
			exercises.append((
				"longstory-%d-%d" % (themeIndex + 1, variant),
				"%s, version %d" % (title, variant),
				_bind(_longStoryItems, themeIndex, variant),
				"longstory",
			))
	return tuple(exercises)


# The category list. Basic is always first. Add a category by adding an entry
# here; the dialog reads this tuple, so it needs no change of its own.
# An exercise is (exerciseId, label, builder, family). The family decides what
# he hears about the exercise and how to place his fingers.
CATEGORIES = (
	("basic", "Basic", _basicExercises()),
	("capitals", "Capitals", _capitalsExercises()),
	("commonwords", "Common words", _numberedExercises("commonwords", "Common words", _commonWordsExercise, "commonwords")),
	("lines", "Lines", _numberedExercises("lines", "Lines", _linesExercise, "lines")),
	("sentence", "Sentence", _numberedExercises("sentence", "Sentence", _sentenceExercise, "sentence")),
	("paragraph", "Paragraph", _numberedExercises("paragraph", "Paragraph", _paragraphExercise, "paragraph")),
	("punctuation", "Punctuation", _numberedExercises("punctuation", "Punctuation", _punctuationExercise, "punctuation")),
	("story", "Story", _storyExercises()),
	("numbers", "Numbers", _numberedExercises("numbers", "Numbers", _numbersExercise, "numbers2")),
	("symbols", "Symbols", _numberedExercises("symbols", "Symbols", _symbolsExercise, "symbols")),
	("names", "Names", _numberedExercises("names", "Names", _namesExercise, "names")),
	("longwords", "Long words", _numberedExercises("longwords", "Long words", _longWordsExercise, "longwords")),
	("onehand", "One hand", _oneHandExercises()),
	("email", "Email and web", _numberedExercises("email", "Email and web", _emailExercise, "email")),
	("mixed", "Mixed review", _numberedExercises("mixed", "Mixed review", _mixedExercise, "mixed")),
	("shortwords", "Short words", _numberedExercises("shortwords", "Short words", _shortWordsExercise, "shortwords")),
	("letterdrills", "Letter drills", _numberedExercises("letterdrills", "Letter drill", _letterDrillExercise, "letterdrills")),
	("endings", "Word endings", _numberedExercises("endings", "Word endings", _endingsExercise, "endings")),
	("everyday", "Everyday words", _numberedExercises("everyday", "Everyday words", _everydayExercise, "everyday")),
	("work", "Work words", _numberedExercises("work", "Work words", _workExercise, "work")),
	("longsentences", "Long sentences", _numberedExercises("longsentences", "Long sentences", _longSentencesExercise, "longsentences")),
	("longparagraph", "Long paragraphs", _numberedExercises("longparagraph", "Long paragraph", _longParagraphExercise, "longparagraph")),
	("punctruns", "Punctuation runs", _numberedExercises("punctruns", "Punctuation run", _punctuationRunsExercise, "punctruns")),
	("capitalruns", "Capital runs", _numberedExercises("capitalruns", "Capital run", _capitalRunsExercise, "capitalruns")),
	("dialogue", "Dialogue", _numberedExercises("dialogue", "Dialogue", _dialogueExercise, "dialogue")),
	("longstory", "Long story", _longStoryExercises()),
)


# ---------------------------------------------------------------- lookup

def category_labels():
	"""[(categoryId, label)] in the order they are offered."""
	return [(categoryId, label) for categoryId, label, exercises in CATEGORIES]


def exercises(categoryId):
	"""[((exerciseId, label))] for one category."""
	for identifier, label, exercises in CATEGORIES:
		if identifier == categoryId:
			return [(entry[0], entry[1]) for entry in exercises]
	return []


def _findExercise(categoryId, exerciseId):
	"""The (exerciseId, label, builder, family) entry for one exercise."""
	for identifier, label, exercises in CATEGORIES:
		if identifier != categoryId:
			continue
		for entry in exercises:
			if exerciseId is None or entry[0] == exerciseId:
				return entry
		break
	return CATEGORIES[0][2][0]


def category_label(categoryId):
	for identifier, label, exercises in CATEGORIES:
		if identifier == categoryId:
			return label
	return CATEGORIES[0][1]


def exercise_label(categoryId, exerciseId):
	entry = _findExercise(categoryId, exerciseId)
	return entry[1] if entry else ""


def exercise_family(categoryId, exerciseId):
	entry = _findExercise(categoryId, exerciseId)
	return entry[3] if entry else ""


def level_name(categoryId, exerciseId):
	"""The name spoken in the score, for example Basic, First row."""
	category = category_label(categoryId)
	exercise = exercise_label(categoryId, exerciseId)
	if not exercise:
		return category
	if exercise.lower().startswith(category.lower()):
		# "Sentence 3" already says which category it is in.
		return exercise
	return "%s, %s" % (category, exercise)


def exercise_description(categoryId, exerciseId):
	return _familyInfo(exercise_family(categoryId, exerciseId))[0]


def exercise_fingers(categoryId, exerciseId):
	return _familyInfo(exercise_family(categoryId, exerciseId))[1]


def exercise_intro(categoryId, exerciseId):
	"""What he hears when Start is pressed, in order, before the first prompt."""
	return [
		"Category: %s." % category_label(categoryId),
		"Exercise: %s." % exercise_label(categoryId, exerciseId),
		exercise_description(categoryId, exerciseId),
		exercise_fingers(categoryId, exerciseId),
		"Get ready.",
	]


def build_lesson(categoryId, exerciseId=None):
	"""Return the list of (kind, text) items for one exercise."""
	entry = _findExercise(categoryId, exerciseId)
	return list(entry[2]())


# ---------------------------------------------------------------- spelling
# The Say letters tick box spells the prompt out letter by letter, for the
# kinds of practice where spelling matters. A drill of single letters or of
# digits is never spelled out: it would say nothing useful.

SPELLING_FAMILIES = frozenset((
	"names", "sentence", "lines", "commonwords", "shortwords",
	"everyday", "work", "longwords", "endings",
))

# Prompts longer than this are not spelled out. Spelling a whole paragraph
# letter by letter would take minutes and help nobody.
SPELLING_MAX_LENGTH = 40

CHARACTER_NAMES = {
	" ": "space",
	".": "full stop",
	",": "comma",
	"'": "apostrophe",
	'"': "quote",
	"?": "question mark",
	"!": "exclamation mark",
	";": "semicolon",
	":": "colon",
	"-": "dash",
	"(": "open bracket",
	")": "close bracket",
	"/": "slash",
	"@": "at sign",
	"&": "and sign",
	"+": "plus",
	"=": "equals",
	"_": "underline",
	"*": "star",
	"%": "percent",
	"#": "hash",
	"$": "dollar",
}


def spelling_matters(categoryId, exerciseId):
	"""Whether this exercise is one where hearing the spelling helps."""
	return exercise_family(categoryId, exerciseId) in SPELLING_FAMILIES


def spell_out(text):
	"""The text spelled letter by letter, or "" when it is too long to spell.

	Letters are separated by commas so the voice says them one at a time, and
	words are separated by full stops so there is a clear break between them.
	"""
	if not text or len(text) > SPELLING_MAX_LENGTH:
		return ""
	words = []
	for word in text.split():
		letters = [CHARACTER_NAMES.get(character, character) for character in word]
		if letters:
			words.append(", ".join(letters))
	return ". ".join(words)


def prompt_speech(text, sayLetters, categoryId, exerciseId):
	"""What to say for one prompt: the text, and its spelling when asked for."""
	if not sayLetters or not spelling_matters(categoryId, exerciseId):
		return text
	spelling = spell_out(text)
	if not spelling:
		return text
	return "%s. %s" % (text, spelling)


def lesson_character_count(items):
	"""Total characters in a lesson: the highest score a learner can reach."""
	return sum(len(text) for kind, text in items if kind == TYPE)


class LessonSession(object):
	"""Tracks one run through a lesson from the real keystrokes.

	Everything reported at the end comes from these counters.
	"""

	def __init__(self, items, levelName=""):
		self.items = list(items)
		self.levelName = levelName or ""
		self.totalCharacters = lesson_character_count(self.items)
		self.index = -1
		self.current = None
		self.position = 0
		self.correctKeys = 0
		self.wrongKeys = 0
		self.lettersTyped = 0
		self.wordsTyped = 0
		self.startedAt = None
		self.lastKeyAt = None
		self.active = False

	def next_item(self):
		"""Return the next (kind, text) pair, or None when the lesson is over."""
		self.index += 1
		if self.index >= len(self.items):
			self.active = False
			self.current = None
			return None
		kind, text = self.items[self.index]
		if kind == TYPE:
			self.current = text
			self.position = 0
			self.active = True
		return (kind, text)

	def expected(self):
		"""The character the learner should type now, or None."""
		if not self.current or self.position >= len(self.current):
			return None
		return self.current[self.position]

	def accept(self):
		"""Record a correct keystroke. Returns True when the current item is finished."""
		self._stamp()
		self.correctKeys += 1
		character = self.current[self.position] if self.current else ""
		if character and not character.isspace():
			self.lettersTyped += 1
		self.position += 1
		if not self.current or self.position >= len(self.current):
			self.active = False
			# A word is counted when its last character is typed. A single
			# character drill item is a letter, not a word.
			if character and not character.isspace() and len(self.current) > 1:
				self.wordsTyped += 1
			return True
		if character.isspace():
			self.wordsTyped += 1
		return False

	def reject(self):
		"""Record a wrong keystroke."""
		self._stamp()
		self.wrongKeys += 1

	def backspace(self):
		if self.position > 0:
			self.position -= 1

	def _stamp(self):
		now = time.monotonic()
		if self.startedAt is None:
			self.startedAt = now
		self.lastKeyAt = now

	def summary(self):
		total = self.correctKeys + self.wrongKeys
		accuracy = int(round(100.0 * self.correctKeys / total)) if total else 0
		seconds = 0.0
		if self.startedAt is not None and self.lastKeyAt is not None:
			seconds = max(self.lastKeyAt - self.startedAt, 0.0)
		wpm = 0
		if seconds > 0 and self.correctKeys:
			wpm = int(round((self.correctKeys / 5.0) / (seconds / 60.0)))
		# One point per correct keystroke, one point lost per wrong keystroke.
		# Capped at the level total so retyping after a backspace cannot inflate it.
		score = max(0, self.correctKeys - self.wrongKeys)
		if self.totalCharacters:
			score = min(score, self.totalCharacters)
		# The mark he hears first: out of 100, from the real keystrokes of this
		# exercise. Every correct key earns marks, every wrong key costs one,
		# and the exercise total is the full 100.
		marks = 0
		if self.totalCharacters:
			marks = int(round(100.0 * score / self.totalCharacters))
			marks = max(0, min(100, marks))
		return {
			"level": self.levelName,
			"correctKeys": self.correctKeys,
			"wrongKeys": self.wrongKeys,
			"lettersTyped": self.lettersTyped,
			"wordsTyped": self.wordsTyped,
			"accuracy": accuracy,
			"seconds": round(seconds, 1),
			"wpm": wpm,
			"score": score,
			"outOf": self.totalCharacters,
			"marks": marks,
			"marksOutOf": 100,
		}


def summary_speech(summary):
	"""Plain English report of a finished exercise, for the separate voice."""
	level = summary.get("level") or "Exercise"
	marks = summary.get("marks", 0)
	if not summary["correctKeys"] and not summary["wrongKeys"]:
		return "No keys were typed. Your score is 0 out of 100. %s" % level
	parts = ["Congratulations! Your score is %d out of 100." % marks]
	parts.append("%s finished." % level)
	parts.append(
		"You typed %d words and %d letters." % (summary["wordsTyped"], summary["lettersTyped"])
	)
	parts.append("%d correct and %d wrong." % (summary["correctKeys"], summary["wrongKeys"]))
	parts.append("Your accuracy was %d percent." % summary["accuracy"])
	parts.append("Your speed was %d words per minute." % summary["wpm"])
	return " ".join(parts)
