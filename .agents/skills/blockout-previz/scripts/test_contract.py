"""Regression checks for failure modes, not video-quality certification."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

from shot_contract import (ContractError, build_spec, compile_plan, fingerprint,
                           permission, prompt, read, review_check, segment_payload, validate)

EXAMPLE = Path(__file__).resolve().parents[1]/'examples/shot-plan.json'


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.plan = read(EXAMPLE)

    def rejected(self):
        with self.assertRaises(ContractError):
            validate(self.plan)

    def test_example_and_unknown_platform(self):
        self.assertTrue(validate(self.plan))

    def test_existing_timeline_local_edit_keeps_global_frames(self):
        self.plan['frame_range'] = [1001,1144]
        for key in ('shots','events','segments','dialogue'):
            for row in self.plan[key]: row['frames'] = [f+1000 for f in row['frames']]
        for event in self.plan['events']:
            for a in event['anchors']: a['frame'] += 1000
        validate(self.plan)
        permission(self.plan,'npc','right_hand',1072)
        self.assertIn('1.000—1.875秒',prompt(self.plan,self.plan['segments'][0]))

    def test_unused_cast_not_constructed(self):
        self.plan['actors'].append({'id':'unused','name':'未出场','height_m':1.6,'color':[.2,.2,.2],'assets':[]})
        self.assertNotIn('unused',build_spec(self.plan)['actors'])

    def test_identity_mapping_survives_simplification(self):
        self.plan['actors'][0]['proxy_label'] = '粉红代理'
        self.plan['assets'][0].update(status='confirmed',path='lead.png')
        text = prompt(self.plan,self.plan['segments'][1])
        self.assertIn('主角＝粉红代理；外观参考：@lead_ref',text)

    def test_per_shot_role_not_permanent_cast_rank(self):
        permission(self.plan, 'npc', 'right_hand', 72)
        with self.assertRaises(ContractError):
            permission(self.plan, 'npc', 'right_hand', 20)

    def test_background_has_no_joint_builder(self):
        specs = build_spec(self.plan)['actors']
        self.assertEqual(specs['extra']['articulated_parts'], [])
        self.assertEqual(specs['lead']['articulated_parts'], [])
        self.assertEqual(specs['npc']['articulated_parts'], ['right_hand'])

    def test_cannot_sneak_hand_into_background_profile(self):
        self.plan['shots'][0]['actors']['extra']['controls']['right_hand'] = {
            'reason': 'make picture lively', 'events': ['notice']}
        self.rejected()

    def test_no_automatic_dance_cycle(self):
        self.plan['shots'][0]['actors']['lead']['controls']['dance'] = {
            'reason': 'temporary beat', 'events': ['notice']}
        self.rejected()

    def test_specified_profile_requires_specified_event(self):
        r = self.plan['shots'][0]['actors']['lead']; r['profile'] = 'specified'
        r['controls']['dance'] = {'reason': 'source requires dance', 'events': ['notice']}
        self.rejected()

    def test_explicit_detail_exception_allowed(self):
        r = self.plan['shots'][0]['actors']['lead']; r['profile'] = 'specified'
        r['controls']['face'] = {'reason': 'explicit eye closing event', 'events': ['notice']}
        self.plan['events'][0]['kind'] = 'specified'
        self.plan['events'][0]['source'] = 'User explicitly requires eyes to close before the signal.'
        validate(self.plan)

    def test_missing_contact_phase_rejected(self):
        self.plan['events'][1]['anchors'].pop(1)
        self.rejected()

    def test_key_action_cannot_omit_result(self):
        self.plan['events'][0]['kind'] = 'action'
        self.plan['events'][0]['anchors'].pop()
        self.rejected()

    def test_contact_cannot_precede_approach(self):
        self.plan['events'][1]['anchors'][0]['frame'] = 80
        self.rejected()

    def test_action_anchor_requires_constructed_control_plan(self):
        self.plan['shots'][1]['actors']['npc']['controls'] = {}
        self.rejected()

    def test_unrelated_event_rejected(self):
        self.plan['shots'][0]['actors']['lead']['controls']['head_rotation']['events'] = ['handle']
        self.rejected()

    def test_offscreen_performance_rejected(self):
        self.plan['shots'][0]['actors']['lead']['visible'] = False
        self.rejected()

    def test_event_leak_into_earlier_shot_rejected(self):
        self.plan['shots'][0]['events'].append('later_signal')
        self.rejected()

    def test_late_story_not_in_early_prompt(self):
        early = prompt(self.plan, self.plan['segments'][0])
        later = prompt(self.plan, self.plan['segments'][1])
        self.assertNotIn('后段信号', early)
        self.assertIn('后段信号', later)
        self.assertIn('右手接近并碰到门柄', early)

    def test_segment_asset_subset(self):
        second = segment_payload(self.plan, self.plan['segments'][1])
        self.assertEqual([a['id'] for a in second['assets']], ['lead_ref'])

    def test_dialogue_preserved_once(self):
        joined = ''.join(prompt(self.plan, s) for s in self.plan['segments'])
        self.assertEqual(joined.count('等一下。'), 1)
        self.assertIn('1.000—1.875秒', joined)

    def test_split_dialogue_rejected(self):
        self.plan['dialogue'][0]['frames'] = [90, 100]
        self.rejected()

    def test_split_action_rejected(self):
        self.plan['segments'] = [{'id': 'P01', 'frames': [1, 48]}, {'id': 'P02', 'frames': [49, 144]}]
        self.plan['events'][0]['frames'] = [1, 50]
        self.plan['shots'][1]['events'].append('notice')
        self.rejected()

    def test_time_and_identifier_errors(self):
        self.plan['shots'][1]['frames'][0] += 1
        self.rejected()
        self.plan = read(EXAMPLE); self.plan['segments'][0]['id'] = '../escape'
        self.rejected()

    def test_known_platform_limits_enforced(self):
        self.plan['platform'] = {'verified': True, 'entry': 'test', 'model': 'test', 'mode': 'test',
            'evidence': 'test fixture only', 'max_output_seconds': 3, 'max_reference_seconds': 3}
        self.rejected()

    def test_copy_only_used_confirmed_assets_and_preserve_outputs(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td); (root/'source.png').write_bytes(b'test-asset-bytes')
            self.plan['assets'][0].update(status='confirmed', path='source.png')
            self.plan['assets'][1].update(status='candidate', path='DO_NOT_COPY.png')
            p = root/'plan.json'; p.write_text(json.dumps(self.plan), encoding='utf8')
            compile_plan(p, root/'out', True)
            self.assertEqual((root/'out/P01/资产/lead_ref.png').read_bytes(), b'test-asset-bytes')
            self.assertFalse((root/'out/P01/资产/npc_ref.png').exists())
            self.assertNotIn('@npc_ref', (root/'out/P01/生成提示词.txt').read_text(encoding='utf8'))
            with self.assertRaises(ContractError):
                compile_plan(p, root/'out', True)

    def test_missing_copy_fails_before_creating_output(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td); self.plan['assets'][0].update(status='confirmed', path='missing.png')
            p = root/'plan.json'; p.write_text(json.dumps(self.plan), encoding='utf8')
            with self.assertRaises(ContractError):
                compile_plan(p, root/'out', True)
            self.assertFalse((root/'out').exists())

    def test_final_requires_actual_review_record(self):
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaises(ContractError):
                compile_plan(EXAMPLE, Path(td)/'out', final=True)

    def test_final_source_revision_must_match_review(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root/'scene.blend').write_bytes(b'fixture-blend')
            (root/'rough.mp4').write_bytes(b'fixture-video')
            bh = hashlib.sha256((root/'scene.blend').read_bytes()).hexdigest()
            audit = {'plan_hash': fingerprint(self.plan), 'passed': True, 'frames_checked': 144,
                     'blend_file': 'scene.blend', 'blend_sha256': bh}
            review = {'plan_hash': fingerprint(self.plan), 'blend_sha256': 'old-revision',
                'covered_frames': [1,144], 'rate': 1, 'unresolved': [], 'video': 'rough.mp4',
                'video_sha256': hashlib.sha256((root/'rough.mp4').read_bytes()).hexdigest(),
                'checks': {k: True for k in ('story_readability','camera_and_continuity','unwanted_motion','critical_actions')}}
            ap = root/'audit.json'; rp = root/'review.json'; pp = root/'plan.json'
            ap.write_text(json.dumps(audit)); rp.write_text(json.dumps(review)); pp.write_text(json.dumps(self.plan))
            with self.assertRaises(ContractError):
                compile_plan(pp, root/'out', review_path=rp, final=True, animation_audit=ap)
            self.assertFalse((root/'out').exists())
            review['blend_sha256'] = bh; rp.write_text(json.dumps(review))
            report = compile_plan(pp, root/'out', review_path=rp, final=True, animation_audit=ap)
            self.assertEqual(report['status'], 'local_reference_reviewed')
            self.assertEqual(report['seedance_generation'], 'not_tested')

    def test_changed_plan_and_changed_playblast_invalidate_review(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td); p = root/'rough.mp4'; p.write_bytes(b'fixture-not-real-video')
            record = {'plan_hash': fingerprint(self.plan), 'covered_frames': [1,144], 'rate': 1,
                'unresolved': [], 'video': 'rough.mp4', 'video_sha256': hashlib.sha256(p.read_bytes()).hexdigest(),
                'checks': {k: True for k in ('story_readability','camera_and_continuity','unwanted_motion','critical_actions')}}
            review_check(self.plan, record, root)
            changed = deepcopy(self.plan); changed['shots'][0]['intent'] += ' changed'
            with self.assertRaises(ContractError): review_check(changed, record, root)
            p.write_bytes(b'changed')
            with self.assertRaises(ContractError): review_check(self.plan, record, root)


if __name__ == '__main__':
    unittest.main(verbosity=2)
