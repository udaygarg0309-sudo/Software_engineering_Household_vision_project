RULES={'broom':'sweeping','mop':'mopping','vacuum cleaner':'vacuuming','sponge':'scrubbing','cleaning cloth':'wiping','cloth':'wiping','yellow_cloth_candidate':'wiping'}
def classify(objects,events,motion,clip=None,caption=None):
 active=[e for e in events if e['state'] in {'HOLDING','MOVING_OBJECT','TOUCHING'}]
 for e in active:
  label=RULES.get(e['object_class'])
  if label:
   moving=motion.get(e['hand_id'],{}).get('state') in {'MOVING','ACTIVE'}
   if e['object_class']=='yellow_cloth_candidate':
    return {'label':'POSSIBLE_WIPING' if moving and e['state'] in {'TOUCHING','HOLDING','MOVING_OBJECT'} else 'UNCLASSIFIED','confidence':round(.35+.3*e['confidence'] if moving else .2,3),'description':'Possible wiping inferred from a yellow-cloth visual candidate, hand proximity, and hand motion; cloth identity and contact are not verified.', 'evidence':'HSV yellow-region cue + geometric proximity + motion'}
   return {'label':label if moving else 'UNCLASSIFIED','confidence':round(.45+.35*e['confidence'] if moving else .2,3),'description':f"Rule-based inference: hand is geometrically near {e['object_class']}; contact is not directly observed.", 'evidence':'hand-object geometry + motion'}
 if clip and clip['label']!='UNCLASSIFIED' and clip['confidence']>=.55:return {'label':clip['label'],'confidence':clip['confidence'],'description':'CLIP zero-shot semantic prediction; not physical-contact evidence.','evidence':'CLIP'}
 return {'label':'UNKNOWN','confidence':0.,'description':'Insufficient evidence to infer a household activity.','evidence':'insufficient'}
