import unittest

from pygiftparser import parser
from pygiftparser.gift import Essay, MultipleNumerical, Numerical, Short, TrueFalse


class TestGeneralFeedback(unittest.TestCase):
    def test_html_feedback_does_not_create_an_option(self):
        question = parser.parse(r"""
            Rate your knowledge {
                =5
                =4
                ####<p dir\="ltr">Thank you!</p>
            }
        """).questions[0]

        self.assertIsInstance(question.answer, Short)
        self.assertEqual([o.text for o in question.answer.options], ['5', '4'])
        self.assertIsNone(question.answer.options[-1].feedback)
        self.assertEqual(question.general_feedback, r'<p dir\="ltr">Thank you!</p>')
        self.assertIn('General feedback: ' + question.general_feedback, str(question))

    def test_option_feedback_and_missing_word(self):
        first, second = parser.parse(
            'Paris is in {~Spain#No =France#Yes#### See the map.} in Europe.\n\n'
            'A second question {=answer#feedback}'
        ).questions

        self.assertEqual([o.feedback for o in first.answer.options], ['No', 'Yes'])
        self.assertEqual(first.general_feedback, 'See the map.')
        self.assertEqual(first.text_continue, 'in Europe.')
        self.assertIsNone(second.general_feedback)
        self.assertEqual(second.answer.options[0].feedback, 'feedback')

    def test_other_answer_types(self):
        for answer, expected in [
            ('T', TrueFalse), ('#4', Numerical), ('# =4 =5', MultipleNumerical), ('', Essay)
        ]:
            with self.subTest(answer=answer):
                text = 'Question {' + answer + '####Explanation}'
                question = parser.parse(text).questions[0]
                self.assertIsInstance(question.answer, expected)
                self.assertEqual(question.general_feedback, 'Explanation')

    def test_escaped_markers(self):
        question = parser.parse(
            r'Question {=answer#literal \#\#\#\# ####use \{braces\}}'
        ).questions[0]
        self.assertEqual(question.answer.options[0].feedback, r'literal \#\#\#\#')
        self.assertEqual(question.general_feedback, r'use \{braces\}')
