def temporal_state(assessment,motion,seen_frames):
 state=assessment['state']
 if state=='TOUCHING' and seen_frames>=3: state='HOLDING'
 if state=='HOLDING' and motion.get('state') in {'MOVING','ACTIVE'}: state='MOVING_OBJECT'
 return state
