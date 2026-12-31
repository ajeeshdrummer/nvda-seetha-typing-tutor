# -*- coding: utf-8 -*-
"""Run every exercise of every category end to end through the real dialog code."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_addon as T

T.install_fakes()
sys.path.insert(0, T.PLUGIN_PARENT)
import seethaTypingTutor
import seethaTypingTutor.lessons as lessons

dialog = seethaTypingTutor.TypingTutorDialog()
problems = []
total = 0

for categoryIndex, (categoryId, categoryLabel) in enumerate(lessons.category_labels()):
	dialog.categoryCombo.SetSelection(categoryIndex)
	dialog._onCategoryChange(None)
	offered = [item for item, _ in dialog.exerciseCombo.appended]
	if len(offered) != lessons.EXERCISE_COUNT:
		problems.append("%s: dialog offered %d exercises" % (categoryId, len(offered)))
	for exerciseIndex, (exerciseId, exerciseLabel) in enumerate(lessons.exercises(categoryId)):
		dialog.exerciseCombo.SetSelection(exerciseIndex)
		T.SPOKEN[:] = []
		T.BEEPS[:] = []
		dialog._startLesson()
		if not dialog.session.active:
			problems.append("%s/%s: did not start" % (categoryId, exerciseId))
			continue
		items = lessons.build_lesson(categoryId, exerciseId)
		if any(not text.strip() for kind, text in items):
			problems.append("%s/%s: empty prompt" % (categoryId, exerciseId))
		if lessons.spelling_matters(categoryId, exerciseId):
			word = [text for kind, text in items if kind == "type"][0]
			spokenWithSpelling = lessons.prompt_speech(word, True, categoryId, exerciseId)
			if spokenWithSpelling != word and not spokenWithSpelling.startswith(word + ". "):
				problems.append("%s/%s: spelling speech wrong" % (categoryId, exerciseId))
		else:
			word = [text for kind, text in items if kind == "type"][0]
			if lessons.prompt_speech(word, True, categoryId, exerciseId) != word:
				problems.append("%s/%s: spelled when it should not be" % (categoryId, exerciseId))
		intro = lessons.exercise_intro(categoryId, exerciseId)
		spokenOnStart = [text for kind, text in T.SPOKEN]
		if spokenOnStart[:len(intro)] != intro:
			problems.append("%s/%s: intro not spoken in order" % (categoryId, exerciseId))
		if intro[2] == lessons.NO_DESCRIPTION or intro[3] == lessons.NO_FINGER_GUIDE:
			problems.append("%s/%s: missing description or finger guidance" % (categoryId, exerciseId))
		keys = T.run_lesson(dialog)
		summary = dialog.session.summary()
		speech = " ".join(text for kind, text in T.SPOKEN)
		total += 1
		if summary["accuracy"] != 100:
			problems.append("%s/%s: accuracy %d" % (categoryId, exerciseId, summary["accuracy"]))
		if summary["score"] != summary["outOf"]:
			problems.append("%s/%s: score %d of %d" % (categoryId, exerciseId, summary["score"], summary["outOf"]))
		if summary["marks"] != 100:
			problems.append("%s/%s: marks %d out of 100" % (categoryId, exerciseId, summary["marks"]))
		resultSpeech = [text for kind, text in T.SPOKEN if " finished" in text]
		if not resultSpeech or not resultSpeech[-1].startswith("Congratulations!"):
			problems.append("%s/%s: no congratulations" % (categoryId, exerciseId))
		if summary["correctKeys"] != lessons.lesson_character_count(lessons.build_lesson(categoryId, exerciseId)):
			problems.append("%s/%s: keystroke count mismatch" % (categoryId, exerciseId))
		if "score is" not in speech:
			problems.append("%s/%s: no score spoken" % (categoryId, exerciseId))
		if any(hz == 220 for hz, length in T.BEEPS):
			problems.append("%s/%s: error beep on a clean run" % (categoryId, exerciseId))
		if not summary["wpm"]:
			problems.append("%s/%s: no speed" % (categoryId, exerciseId))
		if not dialog.textCtrl.focused:
			problems.append("%s/%s: focus not in the typing box" % (categoryId, exerciseId))
	print("%-12s %s ok (%d exercises)" % (categoryId, categoryLabel, len(lessons.exercises(categoryId))))

print()
print("exercises run: %d" % total)
if problems:
	print("PROBLEMS:")
	for item in problems[:40]:
		print(" -", item)
	sys.exit(1)
print("ALL %d EXERCISES IN ALL %d CATEGORIES COMPLETE CLEANLY" % (total, len(lessons.CATEGORIES)))
