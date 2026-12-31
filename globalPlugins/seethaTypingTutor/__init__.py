# -*- coding: utf-8 -*-
# Seetha Typing Tutor - English typing practice for NVDA.
# Copyright (C) 2026 Ajeesh - https://www.ajkl.bar
# GNU General Public License version 2 or later.
#
# This add-on runs completely on the user's computer.
# It makes no network connections, needs no account and has no server side.

import os
import webbrowser

import globalPluginHandler
import globalVars
import gui
import wx
import ui
import tones
import speech
import addonHandler
from scriptHandler import script
from logHandler import log

from . import lessons

addonHandler.initTranslation()

WEBSITE_URL = "https://www.ajkl.bar"
TELEGRAM_URL = "https://t.me/aj_photo_describer_bot"
DEVELOPER_WHATSAPP = "919633997151"

DIALOG_TITLE = _("Seetha Typing Tutor")

WELCOME_MESSAGE = _("Welcome to Seetha Typing Tutor. Developed by Ajeesh.")

THANKYOU_MESSAGE = _("Thank you for using Seetha Typing Tutor. Developed by Ajeesh.")

# The whole window is black with light text.
BLACK_BACKGROUND = wx.Colour(0, 0, 0)
LIGHT_TEXT = wx.Colour(255, 255, 255)

INTRO_SOUND_FILE = "intro.wav"
OUTRO_SOUND_FILE = "outro.wav"

# Holds the voices after the window is gone, so the closing words are not cut
# off when the dialog is destroyed.
_goodbyeSpeakers = []

# SAPI5 SpeechVoiceSpeakFlags
_SVSF_ASYNC = 1
_SVSF_PURGE_BEFORE_SPEAK = 2

# Module level reference so only one practice window is open at a time.
_openDialog = None


def soundPath(fileName):
	"""A sound file packed inside the add-on. Nothing is ever downloaded."""
	return os.path.join(os.path.dirname(os.path.abspath(__file__)), "sounds", fileName)


def playSound(fileName):
	"""Play a bundled sound. Returns the path that was played, or "" on failure."""
	path = soundPath(fileName)
	if not os.path.isfile(path):
		log.debugWarning("Seetha Typing Tutor: the sound file is missing: %s" % path)
		return ""
	try:
		import nvwave

		nvwave.playWaveFile(path)
		return path
	except Exception as error:
		log.debugWarning("Seetha Typing Tutor: nvwave could not play %s: %s" % (fileName, error))
	try:
		import winsound

		winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC)
		return path
	except Exception as error:
		log.debugWarning("Seetha Typing Tutor: %s could not be played: %s" % (fileName, error))
	return ""


# Where the Say letters tick is remembered between sessions.
CONFIG_SECTION = "seethaTypingTutor"
CONFIG_SAY_LETTERS = "sayLetters"


def savedSayLetters():
	"""Whether the Say letters box was ticked last time."""
	try:
		import config

		return bool(config.conf[CONFIG_SECTION][CONFIG_SAY_LETTERS])
	except Exception:
		return False


def saveSayLetters(value):
	"""Remember the tick in NVDA's own configuration."""
	try:
		import config

		config.conf[CONFIG_SECTION][CONFIG_SAY_LETTERS] = bool(value)
		return True
	except Exception as error:
		log.debugWarning("Seetha Typing Tutor: the Say letters setting could not be saved: %s" % error)
		return False


def paintBlack(window):
	"""Black background and light text, on a window and on every control inside it."""
	controls = [window]
	pending = []
	try:
		pending.extend(window.GetChildren())
	except Exception:
		pass
	while pending:
		control = pending.pop()
		controls.append(control)
		try:
			pending.extend(control.GetChildren())
		except Exception:
			pass
	for control in controls:
		try:
			control.SetBackgroundColour(BLACK_BACKGROUND)
		except Exception:
			pass
		try:
			control.SetForegroundColour(LIGHT_TEXT)
		except Exception:
			pass
	try:
		window.Refresh()
	except Exception:
		pass


def introSoundPath():
	return soundPath(INTRO_SOUND_FILE)


def outroSoundPath():
	return soundPath(OUTRO_SOUND_FILE)


def playIntroSound():
	return playSound(INTRO_SOUND_FILE)


def playOutroSound():
	return playSound(OUTRO_SOUND_FILE)


class SapiSpeaker(object):
	"""Speaks text with a Windows SAPI5 voice, separate from NVDA's own voice.

	Nothing is downloaded: it uses a voice that is already installed in Windows.
	"""

	# Clear female English voices first, then the male ones. The first one
	# installed on this computer wins.
	_PREFERRED_VOICES = (
		"zira", "hazel", "eva", "susan", "aria", "libby", "sonia", "natasha", "clara",
		"michelle", "david", "mark", "george", "james", "ryan", "guy",
	)

	def __init__(self):
		self._voice = None
		self._state = "new"  # "new", "ready" or "failed"
		self._voiceName = ""
		self._error = ""

	@property
	def available(self):
		return self._state == "ready"

	@property
	def voiceName(self):
		return self._voiceName

	@property
	def error(self):
		return self._error

	def initialize(self):
		if self._state != "new":
			return self._state == "ready"
		try:
			import comtypes

			try:
				comtypes.CoInitialize()
			except Exception:
				# Already initialised on this thread is fine.
				pass
			import comtypes.client
		except Exception as error:
			self._error = "comtypes could not be loaded: %s" % error
			self._state = "failed"
			log.debugWarning("Seetha Typing Tutor: %s" % self._error)
			return False
		voice = None
		for dynamic in (False, True):
			try:
				voice = comtypes.client.CreateObject("SAPI.SpVoice", dynamic=dynamic)
				break
			except Exception as error:
				self._error = "SAPI5 voice could not be created: %s" % error
				voice = None
		if voice is None:
			self._state = "failed"
			log.debugWarning("Seetha Typing Tutor: %s" % self._error)
			return False
		self._voice = voice
		try:
			self._chooseVoice()
		except Exception as error:
			log.debugWarning("Seetha Typing Tutor: could not choose a voice: %s" % error)
		self._state = "ready"
		log.info("Seetha Typing Tutor: using SAPI5 voice %r" % self._voiceName)
		return True

	def _chooseVoice(self):
		"""Pick a Microsoft English voice when one is installed, otherwise keep the default."""
		tokens = self._voice.GetVoices()
		best = None
		bestScore = -1
		for index in range(len(tokens)):
			try:
				token = tokens[index]
				description = token.GetDescription()
			except Exception:
				continue
			lowered = description.lower()
			score = 0
			for rank, name in enumerate(self._PREFERRED_VOICES):
				if name in lowered:
					score = 100 - rank
					break
			if "english" in lowered:
				score += 20
			if score > bestScore:
				bestScore = score
				best = (token, description)
		if best is None:
			return
		self._voice.Voice = best[0]
		self._voiceName = best[1]

	def speak(self, text, interrupt=True):
		"""Speak text without blocking. Returns False when SAPI5 is not usable."""
		if not text:
			return True
		if not self.initialize():
			return False
		flags = _SVSF_ASYNC
		if interrupt:
			flags |= _SVSF_PURGE_BEFORE_SPEAK
		try:
			self._voice.Speak(text, flags)
			return True
		except Exception as error:
			self._error = "SAPI5 could not speak: %s" % error
			self._state = "failed"
			log.debugWarning("Seetha Typing Tutor: %s" % self._error)
			return False

	def stop(self):
		if self._state != "ready":
			return
		try:
			self._voice.Speak(None, _SVSF_ASYNC | _SVSF_PURGE_BEFORE_SPEAK)
		except Exception:
			pass


class EspeakSpeaker(object):
	"""Speaks with the eSpeak NG voice that ships inside NVDA.

	Every NVDA install has eSpeak NG, so this always has something to say the
	practice text with, even when Windows has no voice of its own and the user
	has nothing to download.
	"""

	def __init__(self):
		self._driver = None
		self._state = "new"  # "new", "ready", "busy" or "failed"
		self._error = ""

	@property
	def available(self):
		return self._state == "ready"

	@property
	def error(self):
		return self._error

	def initialize(self):
		if self._state != "new":
			return self._state == "ready"
		try:
			import synthDriverHandler

			active = None
			try:
				active = synthDriverHandler.getSynth()
			except Exception:
				active = None
			if active is not None and getattr(active, "name", "") == "espeak":
				# NVDA itself is speaking with eSpeak NG right now. Do not take it over.
				self._state = "busy"
				self._error = "NVDA is using eSpeak NG itself"
				return False
			from synthDrivers.espeak import SynthDriver

			driver = SynthDriver()
			driver.rate = 30
			driver.pitch = 40
			self._driver = driver
			self._state = "ready"
			log.info("Seetha Typing Tutor: using the eSpeak NG voice inside NVDA")
			return True
		except Exception as error:
			self._error = "eSpeak NG could not be started: %s" % error
			self._state = "failed"
			log.debugWarning("Seetha Typing Tutor: %s" % self._error)
			return False

	def speak(self, text, interrupt=True):
		if not text:
			return True
		if not self.initialize():
			return False
		try:
			if interrupt:
				self._driver.cancel()
			self._driver.speak([text])
			return True
		except Exception as error:
			self._error = "eSpeak NG could not speak: %s" % error
			self._state = "failed"
			log.debugWarning("Seetha Typing Tutor: %s" % self._error)
			return False

	def stop(self):
		if self._state != "ready":
			return
		try:
			self._driver.cancel()
		except Exception:
			pass


class TypingTutorDialog(wx.Dialog):
	"""The large typing practice window."""

	def __init__(self):
		super().__init__(
			None,
			title=DIALOG_TITLE,
			style=wx.DEFAULT_DIALOG_STYLE | wx.RESIZE_BORDER,
		)
		self.SetName(DIALOG_TITLE)
		self.session = None
		self._currentCategoryId = None
		self._currentExerciseId = None
		self.speaker = SapiSpeaker()
		self.espeakSpeaker = EspeakSpeaker()
		self._closing = False
		self._buildUi()
		self.Bind(wx.EVT_CHAR_HOOK, self._onCharHook)
		self.Bind(wx.EVT_CLOSE, self._onClose)
		self._sizeToScreen()
		self.categoryCombo.SetFocus()
		wx.CallAfter(self._onOpen)

	# Interface

	def _buildUi(self):
		mainSizer = wx.BoxSizer(wx.VERTICAL)

		choicesSizer = wx.BoxSizer(wx.HORIZONTAL)

		categoryLabel = wx.StaticText(self, label=_("Category:"))
		self.categoryCombo = wx.ComboBox(self, style=wx.CB_READONLY)
		self.categoryCombo.SetName(_("Category"))
		for categoryId, label in lessons.category_labels():
			self.categoryCombo.Append(label, categoryId)
		self.categoryCombo.SetSelection(0)
		self.categoryCombo.Bind(wx.EVT_COMBOBOX, self._onCategoryChange)

		exerciseLabel = wx.StaticText(self, label=_("Select exercise:"))
		self.exerciseCombo = wx.ComboBox(self, style=wx.CB_READONLY)
		self.exerciseCombo.SetName(_("Select exercise"))
		self._fillExercises(self._selectedCategoryId())

		self.sayLettersBox = wx.CheckBox(self, label=_("Say letters"))
		self.sayLettersBox.SetName(_("Say letters"))
		self.sayLettersBox.SetValue(savedSayLetters())
		self.sayLettersBox.Bind(wx.EVT_CHECKBOX, self._onSayLetters)

		choicesSizer.Add(categoryLabel, 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 8)
		choicesSizer.Add(self.categoryCombo, 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 24)
		choicesSizer.Add(exerciseLabel, 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 8)
		choicesSizer.Add(self.exerciseCombo, 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 24)
		choicesSizer.Add(self.sayLettersBox, 0, wx.ALIGN_CENTER_VERTICAL)
		mainSizer.Add(choicesSizer, 0, wx.LEFT | wx.RIGHT | wx.BOTTOM | wx.TOP, 10)

		self.promptLabel = wx.StaticText(
			self,
			label=_("Choose a category and an exercise, then press Start."),
		)
		mainSizer.Add(self.promptLabel, 0, wx.LEFT | wx.RIGHT | wx.TOP, 10)

		self.textCtrl = wx.TextCtrl(self, style=wx.TE_MULTILINE | wx.TE_DONTWRAP)
		self.textCtrl.SetName(_("Typing box"))
		try:
			textFont = self.textCtrl.GetFont()
			textFont.SetPointSize(textFont.GetPointSize() + 8)
			self.textCtrl.SetFont(textFont)
		except Exception:
			pass
		self.textCtrl.Bind(wx.EVT_CHAR, self._onChar)
		mainSizer.Add(self.textCtrl, 1, wx.EXPAND | wx.ALL, 10)
		# The typing box stays out of sight, and so out of the Tab order, until an
		# exercise starts. An empty edit box in the middle of the tab order is just
		# something to step over.
		self.textCtrl.Hide()

		buttonSizer = wx.BoxSizer(wx.HORIZONTAL)
		self.startButton = wx.Button(self, label=_("&Start"))
		self.startButton.SetName(_("Start the lesson"))
		self.startButton.Bind(wx.EVT_BUTTON, self._onStart)
		self.contactButton = wx.Button(self, label=_("Contact developer"))
		self.contactButton.SetName(_("Contact the developer on WhatsApp"))
		self.contactButton.Bind(wx.EVT_BUTTON, self._onContactDeveloper)
		self.websiteButton = wx.Button(self, label=_("Website"))
		self.websiteButton.SetName(_("Open the website ajkl.bar"))
		self.websiteButton.Bind(wx.EVT_BUTTON, self._onWebsite)
		self.telegramButton = wx.Button(self, label=_("Telegram bot"))
		self.telegramButton.SetName(_("Open the Telegram bot"))
		self.telegramButton.Bind(wx.EVT_BUTTON, self._onTelegram)
		self.closeButton = wx.Button(self, label=_("&Close"))
		self.closeButton.Bind(wx.EVT_BUTTON, self._onCloseButton)

		for button in (
			self.startButton,
			self.contactButton,
			self.websiteButton,
			self.telegramButton,
			self.closeButton,
		):
			buttonSizer.Add(button, 0, wx.RIGHT, 8)
		mainSizer.Add(buttonSizer, 0, wx.LEFT | wx.RIGHT | wx.BOTTOM, 10)

		self.SetSizer(mainSizer)
		self._paintInterfaceBlack()

	def _paintInterfaceBlack(self):
		paintBlack(self)

	# The two cascading lists

	def _selectedCategoryId(self):
		selection = self.categoryCombo.GetSelection()
		if selection == wx.NOT_FOUND:
			return lessons.CATEGORIES[0][0]
		categoryId = self.categoryCombo.GetClientData(selection)
		if not categoryId:
			return lessons.CATEGORIES[0][0]
		return categoryId

	def _selectedExerciseId(self):
		selection = self.exerciseCombo.GetSelection()
		if selection == wx.NOT_FOUND:
			return None
		return self.exerciseCombo.GetClientData(selection)

	def _fillExercises(self, categoryId):
		"""Refill the exercise list from the category, and select the first one."""
		self.exerciseCombo.Clear()
		for exerciseId, label in lessons.exercises(categoryId):
			self.exerciseCombo.Append(label, exerciseId)
		self.exerciseCombo.SetSelection(0)

	def _onSayLetters(self, event):
		saveSayLetters(self.sayLettersBox.GetValue())

	def _sayLetters(self):
		try:
			return bool(self.sayLettersBox.GetValue())
		except Exception:
			return False

	def _onCategoryChange(self, event):
		self._fillExercises(self._selectedCategoryId())
		self.promptLabel.SetLabel(_("Choose an exercise, then press Start."))

	def _sizeToScreen(self):
		"""Make the window large, filling the screen."""
		try:
			self.SetMinSize((640, 420))
		except Exception:
			pass
		try:
			self.SetSize(wx.GetClientDisplayRect())
		except Exception:
			pass
		try:
			self.Maximize(True)
		except Exception:
			pass

	def _onOpen(self):
		"""Greet the learner: a short chime, then a welcome in the separate voice."""
		self.lastIntroSound = playIntroSound()
		self._warmUpVoice()
		self._speak(WELCOME_MESSAGE, interrupt=True)

	def _warmUpVoice(self):
		"""Set the voice up straight away, so the first prompt is not delayed."""
		if self.speaker.initialize():
			return
		if self.espeakSpeaker.initialize():
			# Nothing to announce: eSpeak NG is part of NVDA and always works.
			log.info("Seetha Typing Tutor: no Windows voice, using eSpeak NG from NVDA")
			return
		ui.message(
			_(
				"No separate voice is available on this computer. NVDA's own voice "
				"will read the practice text instead."
			)
		)

	# Speech

	def _speak(self, text, interrupt=True):
		"""Say something, in this order: the Windows voice, then NVDA's eSpeak NG,
		then NVDA's own selected voice."""
		if not text:
			return
		if self.speaker.speak(text, interrupt):
			return
		if self.espeakSpeaker.speak(text, interrupt):
			return
		try:
			if interrupt:
				speech.cancelSpeech()
			speech.speakMessage(text)
		except Exception:
			ui.message(text)

	# Lesson control

	def _onStart(self, event):
		self._startLesson()

	def _startLesson(self):
		categoryId = self._selectedCategoryId()
		exerciseId = self._selectedExerciseId()
		self._currentCategoryId = categoryId
		self._currentExerciseId = exerciseId
		self.session = lessons.LessonSession(
			lessons.build_lesson(categoryId, exerciseId),
			levelName=lessons.level_name(categoryId, exerciseId),
		)
		self.textCtrl.SetValue("")
		self.textCtrl.Show()
		self.Layout()
		self.textCtrl.SetFocus()
		self._announceExercise(categoryId, exerciseId)
		self._advance(interrupt=False)

	def _announceExercise(self, categoryId, exerciseId):
		"""Say the category, the exercise, what it is and where the fingers go.

		The first line interrupts whatever is still speaking; the rest queue
		behind it, so they are heard in exactly this order.
		"""
		first = True
		for line in lessons.exercise_intro(categoryId, exerciseId):
			if not line:
				continue
			self._speak(line, interrupt=first)
			first = False

	def _advance(self, interrupt=True):
		if not self.session:
			return
		while True:
			item = self.session.next_item()
			if item is None:
				self._finishLesson()
				return
			kind, text = item
			if kind == lessons.SAY:
				self._speak(text, interrupt=interrupt)
				interrupt = False
				continue
			self.promptLabel.SetLabel(_("Type this: ") + text)
			self.Layout()
			self.textCtrl.SetValue("")
			self._speakPrompt(text, interrupt=interrupt)
			return

	def _finishLesson(self):
		summary = self.session.summary()
		message = lessons.summary_speech(summary)
		self.promptLabel.SetLabel(message)
		self.Layout()
		self.textCtrl.SetValue("")
		self._speak(message, interrupt=True)

	def _speakPrompt(self, text, interrupt=True):
		"""Say the prompt, and spell it out when Say letters is ticked."""
		self._speak(
			lessons.prompt_speech(
				text, self._sayLetters(), self._currentCategoryId, self._currentExerciseId
			),
			interrupt=interrupt,
		)

	def _repeatPrompt(self):
		if self.session and self.session.current:
			self._speakPrompt(self.session.current, interrupt=True)

	def _syncText(self):
		if not self.session or not self.session.current:
			return
		self.textCtrl.SetValue(self.session.current[: self.session.position])
		try:
			self.textCtrl.SetInsertionPointEnd()
		except Exception:
			pass

	# Typing

	def _onChar(self, event):
		key = event.GetKeyCode()
		if event.ControlDown() and key in (18, 114):  # Ctrl+R repeats the prompt
			self._repeatPrompt()
			return
		if not self.session or not self.session.active:
			event.Skip()
			return
		if key == wx.WXK_BACK:
			self.session.backspace()
			self._syncText()
			return
		if key in (wx.WXK_RETURN, wx.WXK_NUMPAD_ENTER):
			# A line break is not part of any lesson.
			return
		if key == wx.WXK_TAB:
			event.Skip()
			return
		if key < 32 or key > 126:
			event.Skip()
			return
		expected = self.session.expected()
		if expected is None:
			event.Skip()
			return
		typed = chr(key)
		if typed == expected:
			itemFinished = self.session.accept()
			# A very soft tick, quiet enough not to be annoying.
			tones.beep(1400, 15, 15, 15)
			self.textCtrl.AppendText(typed)
			if itemFinished:
				self._advance()
		else:
			self.session.reject()
			tones.beep(220, 100)

	# Buttons

	def _openUrl(self, url, failureMessage):
		opened = False
		try:
			opened = webbrowser.open(url)
		except Exception:
			opened = False
		if not opened:
			try:
				os.startfile(url)
				opened = True
			except Exception:
				opened = False
		if not opened:
			ui.message(failureMessage)
		return opened

	def _onContactDeveloper(self, event):
		self._openUrl(
			"https://wa.me/" + DEVELOPER_WHATSAPP,
			_("Could not open WhatsApp. The developer's number is 9633997151."),
		)

	def _onWebsite(self, event):
		self._openUrl(WEBSITE_URL, _("Could not open the website."))

	def _onTelegram(self, event):
		self._openUrl(TELEGRAM_URL, _("Could not open the Telegram bot."))

	# Closing

	def _askClose(self):
		if self._closing:
			return True
		dialog = wx.MessageDialog(
			self,
			_("Do you want to close the typing practice?"),
			_("Close"),
			wx.YES_NO | wx.NO_DEFAULT | wx.ICON_QUESTION,
		)
		try:
			try:
				dialog.SetYesNoLabels(_("Yes"), _("No"))
			except Exception:
				pass
			answer = dialog.ShowModal()
		finally:
			dialog.Destroy()
		return answer == wx.ID_YES

	def _doClose(self, sayGoodbye=True):
		"""Close the window. Every way of closing he can use comes through here."""
		global _openDialog
		self._closing = True
		try:
			self.speaker.stop()
		except Exception:
			pass
		if sayGoodbye:
			self.lastOutroSound = playOutroSound()
			self._speak(THANKYOU_MESSAGE, interrupt=True)
			# Keep the voices alive after the window goes, or the last words are cut off.
			_goodbyeSpeakers[:] = [self.speaker, self.espeakSpeaker]
		if _openDialog is self:
			_openDialog = None
		wx.CallAfter(self.Destroy)

	def _onCharHook(self, event):
		if event.GetKeyCode() == wx.WXK_ESCAPE:
			# Escape never closes the window on its own.
			if self._askClose():
				self._doClose()
			return
		event.Skip()

	def _onClose(self, event):
		# The title bar close button and Alt+F4 ask first as well.
		if self._askClose():
			self._doClose()

	def _onCloseButton(self, event):
		self._doClose()


def _getDialog():
	global _openDialog
	if _openDialog is not None:
		try:
			if _openDialog:
				_openDialog.Raise()
				return _openDialog
		except Exception:
			_openDialog = None
	dialog = TypingTutorDialog()
	_openDialog = dialog
	return dialog


class GlobalPlugin(globalPluginHandler.GlobalPlugin):
	scriptCategory = DIALOG_TITLE

	def __init__(self):
		super().__init__()
		if globalVars.appArgs.secure:
			return
		self._menuItem = None
		self._toolsMenu = None
		try:
			self._toolsMenu = gui.mainFrame.sysTrayIcon.toolsMenu
			self._menuItem = self._toolsMenu.Append(
				wx.ID_ANY,
				DIALOG_TITLE,
				_("Open the typing practice window"),
			)
			gui.mainFrame.sysTrayIcon.Bind(wx.EVT_MENU, self._onMenu, self._menuItem)
		except Exception:
			log.error("Seetha Typing Tutor: could not add the Tools menu item", exc_info=True)

	def terminate(self):
		global _openDialog
		try:
			if _openDialog is not None:
				_openDialog._doClose(sayGoodbye=False)
		except Exception:
			pass
		_openDialog = None
		try:
			if self._menuItem is not None and self._toolsMenu is not None:
				self._toolsMenu.Remove(self._menuItem)
		except Exception:
			pass
		super().terminate()

	def _onMenu(self, event):
		self._showDialog()

	def _showDialog(self):
		try:
			dialog = _getDialog()
		except Exception:
			log.error("Seetha Typing Tutor: could not open the practice window", exc_info=True)
			ui.message(_("The typing practice window could not be opened."))
			return
		try:
			gui.mainFrame.prePopup()
			dialog.Show()
			dialog.Raise()
		finally:
			gui.mainFrame.postPopup()

	@script(
		description=_("Opens the Seetha Typing Tutor typing practice window"),
		gesture="kb:NVDA+shift+t",
		category=DIALOG_TITLE,
	)
	def script_openTypingTutor(self, gesture):
		wx.CallAfter(self._showDialog)
