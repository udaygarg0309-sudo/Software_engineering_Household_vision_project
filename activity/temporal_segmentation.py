def segment(records,sample_fps=1.0,min_duration=.2):
 """Merge compatible evidence without manufacturing activity changes."""
 out=[]
 for r in records:
  a=r['activity']; state=sorted({x['state'] for x in r['interactions']}); objects=sorted({x['class'] for x in r['objects']})
  max_gap=max(1.5/max(sample_fps,.01), 1.5)
  # UNKNOWN has no action evidence; merge it across the configured sampling
  # cadence rather than manufacturing a transition at each sampled frame.
  same_evidence=(a['label'] in {'UNKNOWN','UNCLASSIFIED','POSSIBLE_WIPING'} or out and out[-1]['interaction_states']==state)
  compatible=out and out[-1]['activity_label']==a['label'] and same_evidence and r['timestamp']-out[-1]['end_timestamp']<=max_gap
  if compatible:
   s=out[-1];s['end_frame']=r['frame_id'];s['end_timestamp']=r['timestamp'];s['duration_seconds']=round(s['end_timestamp']-s['start_timestamp'],3);s['confidence']=max(s['confidence'],a['confidence']);s['objects']=sorted(set(s['objects'])|set(objects));s['supporting_frame_ids'].append(r['frame_id'])
  else: out.append({'start_frame':r['frame_id'],'end_frame':r['frame_id'],'start_timestamp':r['timestamp'],'end_timestamp':r['timestamp'],'duration_seconds':0.,'activity_label':a['label'],'confidence':a['confidence'],'description':a['description'],'objects':objects,'interaction_states':state,'supporting_frame_ids':[r['frame_id']]})
 # Sparse sampling can leave a legitimate observation with one supporting
 # frame. Preserve UNKNOWN/UNCLASSIFIED evidence instead of exporting an
 # empty segment file; it means no action was inferred, not no processing.
 kept=[s for s in out if s['duration_seconds']>=min_duration or s['activity_label'] in {'UNKNOWN','UNCLASSIFIED','POSSIBLE_WIPING'} or len(out)==1]
 # Bridge at most two missing-evidence samples between the same observable
 # action. The gap remains listed in supporting_frame_ids, so it is not
 # represented as uninterrupted verified contact.
 bridge_seconds=2.1/max(sample_fps,.01)
 merged=[]; index=0
 while index < len(kept):
  current=kept[index]
  if index+2<len(kept) and current['activity_label']=='POSSIBLE_WIPING' and kept[index+1]['activity_label'] in {'UNKNOWN','UNCLASSIFIED'} and kept[index+1]['duration_seconds']<=bridge_seconds and kept[index+2]['activity_label']=='POSSIBLE_WIPING':
   nxt=kept[index+2]; gap=kept[index+1]; current['end_frame']=nxt['end_frame']; current['end_timestamp']=nxt['end_timestamp']; current['duration_seconds']=round(current['end_timestamp']-current['start_timestamp'],3); current['confidence']=max(current['confidence'],nxt['confidence']); current['objects']=sorted(set(current['objects'])|set(gap['objects'])|set(nxt['objects'])); current['interaction_states']=sorted(set(current['interaction_states'])|set(gap['interaction_states'])|set(nxt['interaction_states'])); current['supporting_frame_ids']+=gap['supporting_frame_ids']+nxt['supporting_frame_ids']; index+=3
   while index+1<len(kept) and kept[index]['activity_label'] in {'UNKNOWN','UNCLASSIFIED'} and kept[index]['duration_seconds']<=bridge_seconds and kept[index+1]['activity_label']=='POSSIBLE_WIPING':
    gap=kept[index]; nxt=kept[index+1]; current['end_frame']=nxt['end_frame']; current['end_timestamp']=nxt['end_timestamp']; current['duration_seconds']=round(current['end_timestamp']-current['start_timestamp'],3); current['confidence']=max(current['confidence'],nxt['confidence']); current['objects']=sorted(set(current['objects'])|set(gap['objects'])|set(nxt['objects'])); current['interaction_states']=sorted(set(current['interaction_states'])|set(gap['interaction_states'])|set(nxt['interaction_states'])); current['supporting_frame_ids']+=gap['supporting_frame_ids']+nxt['supporting_frame_ids']; index+=2
   merged.append(current); continue
  merged.append(current); index+=1
 return merged
