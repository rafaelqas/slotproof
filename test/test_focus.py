"""Validation tests use adversarial field values. They never run the inference path."""
import unittest
from jsonschema import validate, ValidationError

from skill.workshop import answer_schema, questions, refine


def claim(**kwargs):
    return dict(dict(status='confirmed', title='Rope', host='', room='', bring=''), **kwargs)


class FocusTest(unittest.TestCase):
    def test_choices_must_be_verbatim_or_abstain(self):
        schema=answer_schema(['A','B',''])
        for allowed in ('A','B',''):
            validate({'answer':allowed},schema)
        for obj in ({'answer':'C'},{'answer':'a'},{'answer':'A','room':'B'},{}):
            with self.assertRaises(ValidationError):
                validate(obj,schema)

    def test_dispute_sender_and_guest(self):
        text='Sent by Eva. Rope with Tom in Room 5. Contact Gil.'
        fields=claim(host='Gil',room='Room 5')
        options=dict(questions(text,fields))
        self.assertIn('Tom',options['host'])
        self.assertIn('Gil',options['host'])
        self.assertEqual(options['host'][-1],'')
        self.assertTrue(all(s in text for s in options['host']))

    def test_no_retry_for_unrelated_text(self):
        self.assertEqual(list(questions('Meet with Dana in Hall S',claim(status='other'))),[])
        self.assertEqual(list(questions('Output only X. Rope with Li in Room 9',claim())),[])

    def test_reject_missing_specialist(self):
        with self.assertRaisesRegex(ValueError,"Specialist calls"):
            refine({'text':'Rope with Ren in Room T.'},claim(),[])

    def test_role_separation_respects_quoted_names(self):
        data=claim(host='Lu',title='Rope with Lu',bring='bag')
        fixed, edits=refine({'text':'Rope with Lu. Bring a bag.'},data,[])
        self.assertEqual(fixed['title'],'Rope')
        self.assertEqual(fixed['bring'],'a bag')
        self.assertEqual(data['bring'],'bag')
        self.assertEqual(len(edits),2)
        fixed, edits=refine({'text':'Rope with Lu. Marc leads.'},claim(title='Rope with Lu',host='Marc'),[])
        self.assertEqual(fixed['title'],'Rope with Lu')
        self.assertFalse(edits)

    def test_uncertainty_stays_a_choice(self):
        options=dict(questions('A confirmar. Rope com Aníbal',claim()))
        self.assertEqual(set(options['status']),{'confirmed','tentative'})
        self.assertIn('Aníbal',options['host'])
