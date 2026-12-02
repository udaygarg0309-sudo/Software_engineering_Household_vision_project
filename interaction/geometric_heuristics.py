from core import point_box_distance,center,iou
def assess(hand,obj,thresholds):
 tips=hand['fingertips']; tip=min(point_box_distance(x,obj['bbox']) for x in tips); palm=point_box_distance(hand['wrist'],obj['bbox']); overlap=iou(hand['bbox'],obj['bbox']); inside=sum(obj['bbox'][0]<=x<=obj['bbox'][2] and obj['bbox'][1]<=y<=obj['bbox'][3] for x,y in tips)
 # A zero distance means a landmark lies in the detected object box. It is
 # geometric overlap, never direct proof of physical contact.
 touch=tip<=thresholds['touch_px'] or inside>=int(thresholds.get('min_inside_fingertips',1))
 if touch: state='TOUCHING'
 elif palm<=thresholds['near_px']: state='NEAR'
 else: state='NO_INTERACTION'
 conf=max(0.,min(1.,1-tip/thresholds['near_px'])) if state!='NO_INTERACTION' else 0.
 return {'state':state,'confidence':conf,'tip_distance':tip,'palm_distance':palm,'bbox_overlap':overlap,'inside_fingertips':inside,'inference':'geometric_proximity_not_physical_contact'}
