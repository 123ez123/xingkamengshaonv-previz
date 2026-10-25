"""Blender integration test, saved to a caller-provided isolated output directory."""
import sys
from pathlib import Path
import json
import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from shot_contract import ContractError, read
from blender_controls import Controls, build_proxy

args = sys.argv[sys.argv.index('--')+1:]
out = Path(args[0]).resolve(); out.mkdir(parents=True, exist_ok=True)
plan = read(HERE.parent/'examples/shot-plan.json')
verify = '--reopen' in args
checks = []

if not verify:
    # This test is only invoked with --factory-startup, never on a user .blend.
    guard = Controls(plan)
    rigs = {a['id']: build_proxy(guard, a['id']) for a in plan['actors']}
    assert rigs['extra']['articulated_parts'] == []
    assert rigs['lead']['articulated_parts'] == []
    assert rigs['npc']['articulated_parts'] == ['right_hand']
    checks.append('selective_construction')
    try: guard.key('extra', 'right_hand', 20, (0,0,0))
    except ContractError: checks.append('background_hand_rejected')
    else: raise AssertionError('background animation accepted')
    try: guard.key('npc', 'right_hand', 20, (.2,0,0))
    except ContractError: checks.append('same_actor_background_interval_rejected')
    else: raise AssertionError('wrong shot accepted')
    for event in plan['events']:
        for a in event['anchors']:
            guard.key(a['actor'], a['channel'], a['frame'], a['value'])
    # Native interpolation must remain unchanged outside the event interval.
    report = guard.audit(); assert report['passed'], report
    checks.append('all_frames_and_action_anchors')
    obj, path = guard.bindings['npc', 'right_hand']
    original = tuple(obj.location)
    obj.location = (.32,-.05,-.06); obj.keyframe_insert(data_path=path, frame=15)
    bad = guard.audit(); assert not bad['passed'], bad
    obj.keyframe_delete(data_path=path, frame=15)
    checks.append('bypassed_direct_key_detected')
    root = rigs['extra']['root']
    root.scale = (1.1,1.1,1.1); root.keyframe_insert(data_path='scale', frame=20)
    bad_scale = guard.audit(); assert not bad_scale['passed'], bad_scale
    root.keyframe_delete(data_path='scale', frame=20)
    # Empty FCurves are removed by Blender when their last key is deleted.
    root.scale = (1,1,1)
    checks.append('undeclared_scale_detected')
    # Remove an essential contact pose: audit must reject the altered outcome.
    obj.keyframe_delete(data_path=path, frame=72)
    missing = guard.audit(); assert not missing['passed'], missing
    guard.key('npc', 'right_hand', 72, [.30,-.25,.10])
    checks.append('missing_contact_detected')
    scene = bpy.context.scene; scene.frame_start = 1; scene.frame_end = 144; scene.render.fps = 24
    scene['test_checks'] = json.dumps(checks)
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'controls_test.blend'))
else:
    guard = Controls.recover(plan)
    checks = json.loads(bpy.context.scene['test_checks'])
    checks.append('saved_controls_recovered')

report = guard.audit(); assert report['passed'], report
scene = bpy.context.scene; scene.frame_set(72); bpy.context.view_layer.update()
target = guard.bindings['npc', 'right_hand'][0]
arm = next(o for o in scene.objects if o.type == 'ARMATURE' and o.get('previz_actor') == 'npc')
evaluated = arm.evaluated_get(bpy.context.evaluated_depsgraph_get())
tail = evaluated.matrix_world @ evaluated.pose.bones['lower'].tail
delta = (tail-target.matrix_world.translation).length
assert delta < .025, ('native IK missed hand', delta)
checks.append('native_ik_reaches_target')
report.update(integration_checks=checks, ik_target_delta_m=delta, reopened=verify)
(out/('blender_reopen_check.json' if verify else 'blender_check.json')).write_text(
    json.dumps(report, ensure_ascii=False, indent=2), encoding='utf8')
print('BLENDER_CONTROLS_OK', len(checks), 'reopened', verify, flush=True)
