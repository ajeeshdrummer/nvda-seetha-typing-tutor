# -*- coding: utf-8 -*-
"""Offline tests for AJ Typing Tutor.

NVDA and wxPython only exist on Windows, so this file fakes them.
It exercises the real plugin module: the menu item, the dialog build,
lesson start, every keystroke path, the beeps and the spoken score.
"""

import os
import sys
import types
import builtins

PLUGIN_PARENT = os.path.join(
	os.path.dirname(os.path.abspath(__file__)), os.pardir, "globalPlugins"
)


# ---------------------------------------------------------------- fake NVDA

def _module(name, **attrs):
	m = types.ModuleType(name)
	for key, value in attrs.items():
		setattr(m, key, value)
	sys.modules[name] = m
	return m


SPOKEN = []
ESPEAK_SPOKEN = []
SAPI_SPOKEN = []
MESSAGES = []
BEEPS = []
MENU_ITEMS = []
SOUNDS_PLAYED = []


class _Log(object):
	def info(self, *a, **k):
		pass

	def debug(self, *a, **k):
		pass

	def debugWarning(self, *a, **k):
		pass

	def warning(self, *a, **k):
		pass

	def error(self, *a, **k):
		print("LOG ERROR:", a[0] if a else "")


class _GlobalPluginBase(object):
	def __init__(self):
		pass

	def terminate(self):
		pass


class _ToolsMenu(object):
	def Append(self, id, label, help=""):
		MENU_ITEMS.append(label)
		return 1000 + len(MENU_ITEMS)

	def Remove(self, item):
		MENU_ITEMS.remove(item) if item in MENU_ITEMS else None


class _SysTray(object):
	def __init__(self):
		self.toolsMenu = _ToolsMenu()

	def Bind(self, *a, **k):
		pass


class _MainFrame(object):
	def __init__(self):
		self.sysTrayIcon = _SysTray()

	def prePopup(self):
		pass

	def postPopup(self):
		pass


def _script(**kwargs):
	def decorator(func):
		func.__script__ = kwargs
		return func
	return decorator


# ---------------------------------------------------------------- fake wx

STUB_ANSWER = None


class _Font(object):
	def GetPointSize(self):
		return 10

	def SetPointSize(self, value):
		pass

	def SetWeight(self, value):
		pass


class _Window(object):
	def __init__(self, *args, **kwargs):
		self._name = ""
		self._label = kwargs.get("label", "")
		self.destroyed = False
		self.shown = False
		self.focused = False
		self.appended = []
		self.selection = 0
		self.value = ""
		self.children = []
		self.background = None
		self.foreground = None
		self.refreshed = False
		if args and isinstance(args[0], _Window):
			args[0].children.append(self)

	def GetChildren(self):
		return list(self.children)

	def SetBackgroundColour(self, colour):
		self.background = colour

	def GetBackgroundColour(self):
		return self.background

	def SetForegroundColour(self, colour):
		self.foreground = colour

	def GetForegroundColour(self):
		return self.foreground

	def Refresh(self, *args, **kwargs):
		self.refreshed = True

	def SetName(self, name):
		self._name = name

	def GetName(self):
		return self._name

	def Bind(self, *args, **kwargs):
		pass

	def SetSizer(self, sizer):
		self.sizer = sizer

	def SetMinSize(self, size):
		pass

	def SetSize(self, size):
		self.size = size

	def GetSize(self):
		return (1024, 768)

	def Maximize(self, flag=True):
		self.maximized = flag

	def GetFont(self):
		return _Font()

	def SetFont(self, font):
		pass

	def SetFocus(self):
		self.focused = True

	def Raise(self):
		pass

	def Show(self, show=True):
		self.shown = show

	def Hide(self):
		self.shown = False

	def IsShown(self):
		return self.shown

	def Layout(self):
		self.laidOut = True

	def Destroy(self):
		self.destroyed = True

	def __bool__(self):
		return not self.destroyed


class _Dialog(_Window):
	def EndModal(self, result):
		pass


class _StaticText(_Window):
	def SetLabel(self, label):
		self._label = label

	def GetLabel(self):
		return self._label


class _ComboBox(_Window):
	def Append(self, item, clientData=None):
		self.appended.append((item, clientData))

	def Clear(self):
		self.appended = []
		self.selection = 0

	def SetSelection(self, index):
		self.selection = index

	def GetSelection(self):
		return self.selection

	def GetClientData(self, index):
		if 0 <= index < len(self.appended):
			return self.appended[index][1]
		return None


class _TextCtrl(_Window):
	def SetValue(self, value):
		self.value = value

	def GetValue(self):
		return self.value

	def AppendText(self, text):
		self.value += text

	def SetInsertionPointEnd(self):
		pass


class _Button(_Window):
	pass


class _CheckBox(_Window):
	def SetValue(self, value):
		self.value = bool(value)

	def GetValue(self):
		return bool(self.value)


class _MessageDialog(_Window):
	def __init__(self, parent, message, title, style):
		super().__init__()
		self.message = message
		self.title = title
		self.style = style
		self.yesLabel = None
		self.noLabel = None

	def SetYesNoLabels(self, yes, no):
		self.yesLabel = yes
		self.noLabel = no

	def ShowModal(self):
		MESSAGES.append(("modal", self.message, self.yesLabel, self.noLabel))
		return STUB_ANSWER


class _BoxSizer(object):
	def __init__(self, orient):
		self.orient = orient
		self.children = []

	def Add(self, item, proportion=0, flag=0, border=0):
		self.children.append(item)


def _build_wx():
	wx = types.ModuleType("wx")
	names = [
		"DEFAULT_DIALOG_STYLE", "RESIZE_BORDER", "VERTICAL", "HORIZONTAL", "ALL", "LEFT",
		"RIGHT", "TOP", "BOTTOM", "EXPAND", "ALIGN_CENTER_VERTICAL", "CB_READONLY",
		"TE_MULTILINE", "TE_DONTWRAP", "EVT_CHAR_HOOK", "EVT_CLOSE", "EVT_CHAR",
		"EVT_COMBOBOX", "EVT_CHECKBOX",
		"EVT_BUTTON", "EVT_MENU", "FONTWEIGHT_BOLD", "YES_NO", "NO_DEFAULT",
		"ICON_QUESTION", "ID_YES", "ID_NO", "ID_ANY", "NOT_FOUND", "WXK_ESCAPE",
		"WXK_BACK", "WXK_RETURN", "WXK_NUMPAD_ENTER", "WXK_TAB",
	]
	for index, name in enumerate(names, start=1):
		setattr(wx, name, index)
	wx.ID_YES = 5103
	wx.ID_NO = 5104
	wx.NOT_FOUND = -1
	wx.WXK_ESCAPE = 27
	wx.WXK_BACK = 8
	wx.WXK_RETURN = 13
	wx.WXK_NUMPAD_ENTER = 13
	wx.WXK_TAB = 9
	wx.Dialog = _Dialog
	wx.StaticText = _StaticText
	wx.ComboBox = _ComboBox
	wx.CheckBox = _CheckBox
	wx.TextCtrl = _TextCtrl
	wx.Button = _Button
	wx.MessageDialog = _MessageDialog
	wx.BoxSizer = _BoxSizer
	wx.Colour = lambda red, green, blue: (red, green, blue)
	wx.GetClientDisplayRect = lambda: (0, 0, 1920, 1080)
	wx.CallAfter = lambda func, *args, **kwargs: func(*args, **kwargs)
	sys.modules["wx"] = wx
	return wx


class _Conf(dict):
	def __missing__(self, key):
		self[key] = {}
		return self[key]


def install_fakes():
	_module("logHandler", log=_Log())
	_module("globalPluginHandler", GlobalPlugin=_GlobalPluginBase)
	_module("globalVars", appArgs=types.SimpleNamespace(secure=False))
	_module("gui", mainFrame=_MainFrame())
	_module("ui", message=lambda text: SPOKEN.append(("ui", text)))
	_module(
		"tones",
		beep=lambda hz, length, left=50, right=50: BEEPS.append((hz, length)),
	)
	_module(
		"speech",
		cancelSpeech=lambda: None,
		speakMessage=lambda text: SPOKEN.append(("nvda-voice", text)),
	)
	_module("addonHandler", initTranslation=lambda: setattr(builtins, "_", lambda s: s))
	_module("scriptHandler", script=_script)
	_module("comtypes", __version__="fake")
	_module("config", conf=_Conf())

	_module("nvwave", playWaveFile=lambda path, *a, **k: SOUNDS_PLAYED.append(path))
	# comtypes.client is deliberately left broken, so the SAPI5 fallback path is tested.
	return _build_wx()




def install_fake_sapi(voices):
	"""Make comtypes.client hand out a SAPI5-like voice with these voices in it."""
	comtypes = sys.modules["comtypes"]
	client = types.ModuleType("comtypes.client")

	class Token(object):
		def __init__(self, description, ident):
			self.Id = ident
			self._description = description

		def GetDescription(self):
			return self._description

	class Voice(object):
		def __init__(self):
			self.Voice = None

		def GetVoices(self):
			return [Token(description, ident) for description, ident in voices]

		def Speak(self, text, flags=0):
			if text is None:
				return
			SAPI_SPOKEN.append(text)

	client.CreateObject = lambda name, **kwargs: Voice()
	comtypes.client = client
	sys.modules["comtypes.client"] = client


def install_fake_espeak():
	"""Make NVDA's own eSpeak NG synth driver importable."""
	package = types.ModuleType("synthDrivers")
	package.__path__ = []
	module = types.ModuleType("synthDrivers.espeak")

	class SynthDriver(object):
		def __init__(self):
			self.rate = 0
			self.pitch = 0
			self.cancelled = 0

		def speak(self, speechSequence):
			ESPEAK_SPOKEN.append(" ".join(item for item in speechSequence if isinstance(item, str)))

		def cancel(self):
			self.cancelled += 1

	module.SynthDriver = SynthDriver
	package.espeak = module
	sys.modules["synthDrivers"] = package
	sys.modules["synthDrivers.espeak"] = module
	_module("synthDriverHandler", getSynth=lambda: types.SimpleNamespace(name="oneCore"))


def remove_fake_espeak():
	sys.modules.pop("synthDrivers.espeak", None)
	sys.modules.pop("synthDrivers", None)


def remove_fake_sapi():
	comtypes = sys.modules["comtypes"]
	if hasattr(comtypes, "client"):
		del comtypes.client
	sys.modules.pop("comtypes.client", None)


# ---------------------------------------------------------------- tests

class FakeEvent(object):
	def __init__(self, keyCode, control=False):
		self.keyCode = keyCode
		self.control = control
		self.skipped = False
		self.stopped = False

	def GetKeyCode(self):
		return self.keyCode

	def ControlDown(self):
		return self.control

	def Skip(self):
		self.skipped = True

	def StopPropagation(self):
		self.stopped = True


failures = []


def check(condition, label):
	if condition:
		print("  ok   %s" % label)
	else:
		print("  FAIL %s" % label)
		failures.append(label)


def run_lesson(dialog, wrongEvery=0, charDelay=0.12):
	"""Type a whole lesson, optionally making a wrong keystroke every N keys."""
	import seethaTypingTutor.lessons as lessons

	clock = [1000.0]
	original = lessons.time.monotonic
	lessons.time.monotonic = lambda: clock[0]
	typed = 0
	try:
		while True:
			expected = dialog.session.expected()
			if expected is None:
				break
			typed += 1
			if wrongEvery and typed % wrongEvery == 0:
				wrong = "q" if expected != "q" else "z"
				dialog._onChar(FakeEvent(ord(wrong)))
			else:
				dialog._onChar(FakeEvent(ord(expected)))
			clock[0] += charDelay
			if typed > 5000:
				raise AssertionError("lesson did not finish")
	finally:
		lessons.time.monotonic = original
	return typed


def main():
	wx = install_fakes()
	sys.path.insert(0, PLUGIN_PARENT)
	import seethaTypingTutor
	import seethaTypingTutor.lessons as lessons

	print("import: plugin module loaded")
	check(hasattr(seethaTypingTutor, "GlobalPlugin"), "GlobalPlugin class exists")
	check(hasattr(seethaTypingTutor, "TypingTutorDialog"), "dialog class exists")

	gesture = getattr(seethaTypingTutor.GlobalPlugin.script_openTypingTutor, "__script__", {})
	print("  script metadata: %r" % (gesture,))
	check(gesture.get("gesture") == "kb:NVDA+shift+t", "gesture is NVDA+shift+t")

	plugin = seethaTypingTutor.GlobalPlugin()
	check("Seetha Typing Tutor" in MENU_ITEMS, "Tools menu item added: %r" % (MENU_ITEMS,))

	# Dialog build
	dialog = seethaTypingTutor.TypingTutorDialog()
	categories = [item for item, _ in dialog.categoryCombo.appended]
	print("  categories: %r" % (categories,))
	check(len(categories) == 26, "twenty-six categories offered")
	check(categories[0] == "Basic", "first category is Basic")
	for name in ("Capitals", "Common words", "Lines", "Sentence", "Paragraph", "Punctuation",
					"Story", "Numbers", "Symbols", "Names", "Long words", "One hand",
					"Email and web", "Mixed review", "Short words", "Letter drills",
					"Word endings", "Everyday words", "Work words", "Long sentences",
					"Long paragraphs", "Punctuation runs", "Capital runs", "Dialogue",
					"Long story"):
		check(name in categories, "category %r offered" % name)
	check(not hasattr(dialog, "languageCombo"), "no language box: English only")
	check(hasattr(dialog, "exerciseCombo"), "the second box is Select exercise")
	check(hasattr(dialog, "sayLettersBox"), "there is a Say letters tick box")
	check(dialog.sayLettersBox._label == "Say letters", "its label reads Say letters")
	check(dialog.sayLettersBox.GetValue() is False, "it starts unticked")

	# Every category offers fifty exercises, and the list follows the category
	for index, (categoryId, label) in enumerate(lessons.category_labels()):
		dialog.categoryCombo.SetSelection(index)
		dialog._onCategoryChange(None)
		labels = [item for item, _ in dialog.exerciseCombo.appended]
		check(len(labels) == 50, "%s offers 50 exercises (got %d)" % (label, len(labels)))
		check(len(set(labels)) == 50, "%s exercise names are all different" % label)
	dialog.categoryCombo.SetSelection(0)
	dialog._onCategoryChange(None)
	check([item for item, _ in dialog.exerciseCombo.appended][:2] == ["Letters", "First row"],
		"Basic starts with Letters then First row")
	check(dialog.maximized, "dialog is maximized to fill the screen")
	check(dialog.size == (0, 0, 1920, 1080), "dialog sized to the display: %r" % (dialog.size,))

	# The greeting: a chime and a welcome in the separate voice
	check(dialog.lastIntroSound.endswith("sounds/intro.wav"),
		"the bundled intro sound was found: %r" % (dialog.lastIntroSound,))
	check(SOUNDS_PLAYED and SOUNDS_PLAYED[-1].endswith("sounds/intro.wav"),
		"the intro music was played: %r" % (SOUNDS_PLAYED,))
	check(any("Welcome to Seetha Typing Tutor. Developed by Ajeesh." in text for kind, text in SPOKEN),
		"the welcome was spoken")
	import wave as waveModule
	with waveModule.open(dialog.lastIntroSound) as soundFile:
		seconds = soundFile.getnframes() / float(soundFile.getframerate())
	check(0.5 <= seconds <= 2.0, "the intro music is short: %.2f seconds" % seconds)
	with waveModule.open(seethaTypingTutor.outroSoundPath()) as outroFile:
		outroSeconds = outroFile.getnframes() / float(outroFile.getframerate())
	check(0.5 <= outroSeconds <= 2.0, "the closing music is short: %.2f seconds" % outroSeconds)

	# A black window
	controls = []

	def collect(window):
		for child in window.GetChildren():
			controls.append(child)
			collect(child)

	collect(dialog)
	check(len(controls) > 5, "the window has its controls: %d" % len(controls))
	check(dialog.background == (0, 0, 0), "the window background is black: %r" % (dialog.background,))
	notBlack = [control for control in controls if control.background != (0, 0, 0)]
	check(not notBlack, "every control is black (%d checked)" % len(controls))
	notLight = [control for control in controls if control.foreground != (255, 255, 255)]
	check(not notLight, "every control has light text")

	# Clutter removed, the typing box kept
	staticLabels = [control._label for control in controls if isinstance(control, _StaticText)]
	print("  static labels left: %r" % (staticLabels,))
	check(not any("Press Escape to leave" in label for label in staticLabels),
		"the hint paragraph is gone")
	check("Seetha Typing Tutor" not in staticLabels, "the title line is gone")
	check("Category:" in staticLabels and "Select exercise:" in staticLabels,
		"the two list labels stay")
	check(hasattr(dialog, "textCtrl"), "the typing box is still there")
	check(dialog.textCtrl in controls, "the typing box is in the window")
	editBoxes = [control for control in controls if isinstance(control, _TextCtrl)]
	check(len(editBoxes) == 1, "the typing box is the only edit box: %d found" % len(editBoxes))
	check(dialog.textCtrl.IsShown() is False,
		"the empty typing box is not in the Tab order before Start")
	buttonLabels = [control._label for control in controls if isinstance(control, _Button)]
	check(buttonLabels == ["&Start", "Contact developer", "Website", "Telegram bot", "&Close"],
		"the five buttons and nothing else: %r" % (buttonLabels,))

	# Start moves focus into the typing box, after announcing the exercise
	SPOKEN[:] = []
	dialog._startLesson()
	check(dialog.textCtrl.focused, "Start moves focus into the typing box")
	check(dialog.textCtrl.IsShown(), "the typing box appears when the exercise starts")
	check(dialog.session is not None and dialog.session.active, "lesson started")
	spoken = [text for kind, text in SPOKEN]
	print("  spoken on Start: %r" % (spoken[:5],))
	check(spoken[:1] == ["Category: Basic."], "it says the category first")
	check(spoken[1:2] == ["Exercise: Letters."], "then the exercise")
	check(spoken[2:3] == [lessons.exercise_description("basic", "letters")], "then what the exercise is")
	check(spoken[3:4] == [lessons.exercise_fingers("basic", "letters")], "then where the fingers go")
	check(spoken[4:5] == ["Get ready."], "then get ready, then the first prompt")
	firstItem = lessons.build_lesson("basic", "letters")[0][1]
	check(spoken[5:6] == [firstItem], "the first prompt comes last: %r" % (spoken[5:6],))

	# The finger guidance is real for each kind of exercise, not filler
	families = set()
	for categoryId, categoryLabel in lessons.category_labels():
		for exerciseId, exerciseLabel in lessons.exercises(categoryId):
			family = lessons.exercise_family(categoryId, exerciseId)
			families.add(family)
			if lessons.exercise_fingers(categoryId, exerciseId) == lessons.NO_FINGER_GUIDE:
				check(False, "%s/%s has no finger guidance" % (categoryId, exerciseId))
			if lessons.exercise_description(categoryId, exerciseId) == lessons.NO_DESCRIPTION:
				check(False, "%s/%s has no description" % (categoryId, exerciseId))
	check(len(families) >= 20, "families of exercise covered: %d" % len(families))
	check(lessons.exercise_fingers("onehand", "left-1") != lessons.exercise_fingers("onehand", "right-1"),
		"left and right hand drills get different finger guidance")
	check("left hand only" in lessons.exercise_fingers("onehand", "left-1").lower(),
		"the left drill says left hand only: %r" % lessons.exercise_fingers("onehand", "left-1"))
	check("right hand only" in lessons.exercise_fingers("onehand", "right-1").lower(),
		"the right drill says right hand only")
	check("reach up" in lessons.exercise_fingers("basic", "firstrow").lower(),
		"the top row drill says to reach up")
	check("index fingers take" in lessons.exercise_fingers("basic", "numbers").lower(),
		"the number drill says which finger reaches which digit")
	check("home" in lessons.exercise_fingers("basic", "secondrow").lower(),
		"the home row drill says where the fingers rest")

	# Perfect run of the letters level
	SPOKEN[:] = []
	BEEPS[:] = []
	keys = run_lesson(dialog)
	summary = dialog.session.summary()
	print("  keys typed: %d  summary: %r" % (keys, summary))
	check(summary["accuracy"] == 100, "perfect run gives 100 percent accuracy")
	check(summary["wrongKeys"] == 0, "no wrong keystrokes recorded")
	check(summary["lettersTyped"] == 26 + 7, "letters counted: %d" % summary["lettersTyped"])
	check(summary["wordsTyped"] == 0, "single letters are not counted as words: %d" % summary["wordsTyped"])
	check(summary["score"] == summary["outOf"] == 33, "full score on a perfect run")
	check(summary["wpm"] > 0, "speed computed: %d wpm" % summary["wpm"])
	spoken_text = " ".join(text for kind, text in SPOKEN)
	print("  final speech: %s" % spoken_text[-260:])
	resultSpeech = [text for kind, text in SPOKEN if "finished" in text]
	check(resultSpeech and resultSpeech[-1].startswith("Congratulations!"),
		"the score opens with congratulations: %r" % (resultSpeech[-1][:60] if resultSpeech else None,))
	for phrase in ("Your score is 100 out of 100", "Basic, Letters finished", "words and", "correct and",
					"wrong", "accuracy was 100 percent", "words per minute"):
		check(phrase in spoken_text, "score mentions %r" % phrase)
	check(summary["marks"] == 100 and summary["marksOutOf"] == 100,
		"a perfect run scores 100 out of 100: %r" % (summary["marks"],))
	check(any(hz == 220 for hz, length in BEEPS) is False, "no error beep on a clean run")

	# Run with mistakes on the Sentence category
	dialog.categoryCombo.SetSelection(4)
	dialog._onCategoryChange(None)
	dialog.exerciseCombo.SetSelection(0)
	SPOKEN[:] = []
	BEEPS[:] = []
	dialog._startLesson()
	check(dialog.session.levelName == "Sentence 1",
		"level name carried: %r" % dialog.session.levelName)
	keys = run_lesson(dialog, wrongEvery=7)
	summary = dialog.session.summary()
	print("  with mistakes: %r" % (summary,))
	check(summary["wrongKeys"] > 0, "wrong keystrokes counted: %d" % summary["wrongKeys"])
	check(summary["accuracy"] < 100, "accuracy below 100: %d" % summary["accuracy"])
	check(summary["score"] < summary["outOf"], "score reduced by mistakes")
	check(0 < summary["marks"] < 100, "the mark out of 100 drops with mistakes: %d" % summary["marks"])
	expected = int(round(100.0 * summary["score"] / summary["outOf"]))
	check(abs(summary["marks"] - expected) <= 1, "the mark comes from the real keystrokes")
	check(any(hz == 220 for hz, length in BEEPS), "error beep played on wrong keys")
	check(any(hz == 1400 for hz, length in BEEPS), "soft tick played on correct keys")
	spoken_text = " ".join(text for kind, text in SPOKEN)
	check("Sentence 1 finished" in spoken_text, "spoken score names the level")

	# Escape asks before closing
	global STUB_ANSWER
	MESSAGES[:] = []
	STUB_ANSWER = wx.ID_NO
	event = FakeEvent(wx.WXK_ESCAPE)
	dialog._onCharHook(event)
	check(len(MESSAGES) == 1, "Escape shows a confirmation box")
	check(MESSAGES and MESSAGES[0][2] == "Yes", "confirmation has Yes and No: %r" % (MESSAGES,))
	check(not event.skipped, "Escape is swallowed, not passed on")
	check(not dialog.destroyed, "No keeps the dialog open")

	STUB_ANSWER = wx.ID_YES
	MESSAGES[:] = []
	SPOKEN[:] = []
	SOUNDS_PLAYED[:] = []
	dialog._onCharHook(FakeEvent(wx.WXK_ESCAPE))
	check(dialog.destroyed, "Yes closes the dialog")
	check([text for kind, text in SPOKEN][:1] == ["Thank you for using Seetha Typing Tutor. Developed by Ajeesh."],
		"Yes on Escape says thank you: %r" % (SPOKEN[:1],))
	check(SOUNDS_PLAYED[-1:] and SOUNDS_PLAYED[-1].endswith("sounds/outro.wav"),
		"Yes on Escape plays the closing music: %r" % (SOUNDS_PLAYED,))

	# The Close button says goodbye as well
	dialog3 = seethaTypingTutor.TypingTutorDialog()
	SPOKEN[:] = []
	SOUNDS_PLAYED[:] = []
	dialog3._onCloseButton(None)
	check(dialog3.destroyed, "the Close button closes the window")
	check([text for kind, text in SPOKEN][:1] == ["Thank you for using Seetha Typing Tutor. Developed by Ajeesh."],
		"the Close button says thank you: %r" % (SPOKEN[:1],))
	check(SOUNDS_PLAYED[-1:] and SOUNDS_PLAYED[-1].endswith("sounds/outro.wav"),
		"the Close button plays the closing music")

	# The title bar close asks first, and then says goodbye
	dialog5 = seethaTypingTutor.TypingTutorDialog()
	SPOKEN[:] = []
	SOUNDS_PLAYED[:] = []
	STUB_ANSWER = wx.ID_YES
	dialog5._onClose(None)
	check(dialog5.destroyed, "the title bar close asks first, then closes")
	check(SOUNDS_PLAYED[-1:] and SOUNDS_PLAYED[-1].endswith("sounds/outro.wav"),
		"the title bar close plays the closing music")

	# Shutting NVDA down or disabling the add-on must not say goodbye
	dialog4 = seethaTypingTutor.TypingTutorDialog()
	SPOKEN[:] = []
	SOUNDS_PLAYED[:] = []
	dialog4._doClose(sayGoodbye=False)
	check(dialog4.destroyed and not SPOKEN and not SOUNDS_PLAYED,
		"no goodbye when the add-on is torn down")

	# A wrong key never advances the position (words level: prompts are longer than one key)
	dialog2 = seethaTypingTutor.TypingTutorDialog()
	dialog2.categoryCombo.SetSelection(4)
	dialog2._onCategoryChange(None)
	dialog2._startLesson()
	expected = dialog2.session.expected()
	wrong = "q" if expected != "q" else "z"
	dialog2._onChar(FakeEvent(ord(wrong)))
	check(dialog2.session.position == 0, "wrong key does not advance")
	check(dialog2.session.wrongKeys == 1, "wrong key is counted")
	dialog2._onChar(FakeEvent(ord(expected)))
	check(dialog2.session.position == 1, "correct key advances (prompt %r)" % dialog2.session.current)
	dialog2._onChar(FakeEvent(wx.WXK_BACK))
	check(dialog2.session.position == 0, "backspace steps back")

	# Other keys pass through untouched
	event = FakeEvent(wx.WXK_TAB)
	dialog2._onChar(event)
	check(event.skipped, "Tab still moves focus")

	# Ctrl+R repeats the prompt
	SPOKEN[:] = []
	dialog2._onChar(FakeEvent(18, control=True))
	check(len(SPOKEN) == 1, "Ctrl+R repeats the prompt")

	# Say letters: the word alone when unticked, spelled out when ticked
	categoryIds = [categoryId for categoryId, label in lessons.category_labels()]
	dialog.categoryCombo.SetSelection(categoryIds.index("names"))
	dialog._onCategoryChange(None)
	namesExerciseId = dialog.exerciseCombo.GetClientData(0)
	firstWord = [text for kind, text in lessons.build_lesson("names", namesExerciseId) if kind == "type"][0]
	dialog.sayLettersBox.SetValue(False)
	SPOKEN[:] = []
	dialog._startLesson()
	check(any(text == firstWord for kind, text in SPOKEN),
		"unticked, the word is said once and not spelled: %r" % (firstWord,))
	check(not any(text.startswith(firstWord + ". ") for kind, text in SPOKEN),
		"unticked, nothing is spelled")
	dialog.sayLettersBox.SetValue(True)
	SPOKEN[:] = []
	dialog._startLesson()
	spelled = [text for kind, text in SPOKEN if text.startswith(firstWord + ". ")]
	check(spelled == [firstWord + ". " + lessons.spell_out(firstWord)],
		"ticked, the word is said and then spelled letter by letter: %r" % (spelled[:1],))
	check(dialog.session.current == firstWord, "the typing itself is unchanged by the spelling")
	# A numbers drill is never spelled, even with the box ticked
	dialog.categoryCombo.SetSelection(0)
	dialog._onCategoryChange(None)
	numbersId = [exerciseId for exerciseId, label in lessons.exercises("basic") if label == "Numbers"][0]
	dialog.exerciseCombo.SetSelection([exerciseId for exerciseId, label in lessons.exercises("basic")].index(numbersId))
	SPOKEN[:] = []
	dialog._startLesson()
	numbersItems = [text for kind, text in lessons.build_lesson("basic", numbersId) if kind == "type"]
	spelledNumbers = [
		"%s. %s" % (item, lessons.spell_out(item)) for item in numbersItems
	]
	check(not lessons.spelling_matters("basic", numbersId),
		"a numbers drill is marked as needing no spelling")
	check(not any(text in spelledNumbers for kind, text in SPOKEN),
		"a numbers drill is never spelled")
	check(not lessons.spell_out("x" * 80), "a long line is not spelled out")
	# The tick is remembered
	dialog.sayLettersBox.SetValue(True)
	dialog._onSayLetters(None)
	check(seethaTypingTutor.savedSayLetters() is True, "ticking it is remembered")
	dialog10 = seethaTypingTutor.TypingTutorDialog()
	check(dialog10.sayLettersBox.GetValue() is True, "a new window comes up with the tick still on")
	dialog10.sayLettersBox.SetValue(False)
	dialog10._onSayLetters(None)
	check(seethaTypingTutor.savedSayLetters() is False, "unticking it is remembered too")

	# ---------------------------------------------------------- the voice chain
	# Nothing here is installed yet: no Windows voice, no eSpeak NG.
	remove_fake_sapi()
	remove_fake_espeak()
	SPOKEN[:] = []
	dialog6 = seethaTypingTutor.TypingTutorDialog()
	check(any("No separate voice is available" in text for kind, text in SPOKEN),
		"with no voice at all, it says NVDA's own voice will be used")
	check(any("Welcome to Seetha Typing Tutor" in text for kind, text in SPOKEN),
		"and NVDA's own voice still says the welcome")

	# eSpeak NG, which comes inside NVDA, takes over next.
	install_fake_espeak()
	SPOKEN[:] = []
	ESPEAK_SPOKEN[:] = []
	dialog7 = seethaTypingTutor.TypingTutorDialog()
	check(any("Welcome to Seetha Typing Tutor" in text for text in ESPEAK_SPOKEN),
		"without a Windows voice the welcome comes from NVDA's eSpeak NG: %r" % (ESPEAK_SPOKEN,))
	check(not any("Welcome to Seetha Typing Tutor" in text for kind, text in SPOKEN),
		"NVDA's own selected voice is not used when eSpeak NG is there")
	check(not any("No separate voice is available" in text for kind, text in SPOKEN),
		"nothing is announced when eSpeak NG takes over")
	SPOKEN[:] = []
	ESPEAK_SPOKEN[:] = []
	dialog7._startLesson()
	check(ESPEAK_SPOKEN and "Category: Basic." in ESPEAK_SPOKEN[0],
		"the exercise announcement goes through eSpeak NG as well: %r" % (ESPEAK_SPOKEN[:1],))

	# A Windows voice wins when there is one.
	install_fake_sapi([("Microsoft David Desktop", "id-david"), ("Microsoft Zira Desktop", "id-zira")])
	SPOKEN[:] = []
	ESPEAK_SPOKEN[:] = []
	SAPI_SPOKEN[:] = []
	dialog8 = seethaTypingTutor.TypingTutorDialog()
	check(any("Welcome to Seetha Typing Tutor" in text for text in SAPI_SPOKEN),
		"with a Windows voice, the welcome comes from it")
	check(not ESPEAK_SPOKEN, "eSpeak NG stays out of the way when Windows has a voice")
	check("Zira" in dialog8.speaker.voiceName,
		"a clear female English voice is chosen when Windows has one: %r" % dialog8.speaker.voiceName)

	# Never take eSpeak NG over while NVDA itself is speaking with it.
	remove_fake_sapi()
	install_fake_espeak()
	_module("synthDriverHandler", getSynth=lambda: types.SimpleNamespace(name="espeak"))
	SPOKEN[:] = []
	ESPEAK_SPOKEN[:] = []
	dialog9 = seethaTypingTutor.TypingTutorDialog()
	check(any("Welcome to Seetha Typing Tutor" in text for kind, text in SPOKEN),
		"when NVDA itself is on eSpeak NG, the welcome uses NVDA's voice instead of fighting it")
	remove_fake_espeak()
	remove_fake_sapi()

	print()
	if failures:
		print("FAILURES: %d" % len(failures))
		for item in failures:
			print(" - %s" % item)
		return 1
	print("ALL CHECKS PASSED")
	return 0


if __name__ == "__main__":
	sys.exit(main())
