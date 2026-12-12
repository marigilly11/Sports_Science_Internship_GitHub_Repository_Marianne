"""Recompute experimental kinematic proxies DIRECTLY from original Motive CSVs.

Unlike run_first_table.py, updated segmentation/peak selection can lead to
DIFFERENT proxy scores. Requires the 12 CSVs inside ./data.
No CTW dependency or import is used.
"""
from pathlib import Path
import argparse
import pandas as pd
import numpy as np
import aslr, squat, pushup

STEMS={
  'ASLR': {'Right':'leg-raise-right','Left':'leg-raise-left'},
  'Deep squat':{'standard':'overhead-deep-squat','modified':'overhead-deep-squat-modified'},
  'Trunk stability push-up':{'standard':'trunk-stability-push-up','modified':'trunk-stability-push-up-mod'},
}
REFERENCE={('Elizabeth','ASLR','Right'):2,('Elizabeth','ASLR','Left'):2,
 ('Marianne','ASLR','Right'):2,('Marianne','ASLR','Left'):1,
 ('Elizabeth','Deep squat','modified'):2,('Marianne','Deep squat','modified'):1,
 ('Elizabeth','Trunk stability push-up','modified'):1,
 ('Marianne','Trunk stability push-up','modified'):1}


def main():
    """Reanalyze available activity recordings and write feature/summary CSVs.

    `--input` selects the CSV directory and `--out` selects the output folder.
    Missing recordings are reported; if none are available, execution stops.
    Results are kinematic proxies, with ASLR neutrality review applied only
    where a manual observation is recorded in `aslr.py`.
    """
    ap=argparse.ArgumentParser()
    ap.add_argument('--input',type=Path,default=Path('data'))
    ap.add_argument('--out',type=Path,default=Path('raw_results'))
    args=ap.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    plots=args.out/'plots';plots.mkdir(exist_ok=True)
    allrows=[]
    for activity,conditions in STEMS.items():
        for condition,stem in conditions.items():
            for subject in ('Elizabeth','Marianne'):
                file=args.input/(subject.lower()+'-'+stem+'.csv')
                if not file.is_file():
                    print('MISSING:',file);continue
                print('Processing:',file.name,flush=True)
                fn={'ASLR':aslr.evaluate,'Deep squat':squat.evaluate,'Trunk stability push-up':pushup.evaluate}[activity]
                if activity=='ASLR':
                    neutral=aslr.MANUAL_STATIONARY_LEG_NEUTRALITY.get(
                        (subject,condition.casefold())
                    )
                    allrows.extend(fn(
                        file,subject,condition,plots,
                        stationary_leg_neutral=neutral,
                    ))
                else:
                    allrows.extend(fn(file,subject,condition,plots))
    if not allrows:
        raise SystemExit('No input files found. Put the original CSVs in the data folder.')
    trials=pd.DataFrame(allrows)
    trials.to_csv(args.out/'raw_trial_features.csv',index=False)
    results=[]
    pushup_assessment_scores={}
    pushup_trials=trials[trials.activity=='Trunk stability push-up']
    for subject,subject_trials in pushup_trials.groupby('subject'):
        condition_scores={}
        for condition,group in subject_trials.groupby('condition'):
            scores=pd.to_numeric(group['kinematic_proxy_score'],errors='coerce').dropna()
            condition_scores[condition]=int(scores.max()) if len(scores) else None
        pushup_assessment_scores[subject]=pushup.assessment_score(
            condition_scores.get('standard'),
            condition_scores.get('modified'),
        )
    for (subject,activity,condition,side),g in trials.groupby(['subject','activity','condition','side'],dropna=False):
        column=(
            'neutrality_adjusted_proxy_score' if activity=='ASLR' else
            'depth_proxy_score' if activity=='Deep squat' else
            'kinematic_proxy_score'
        )
        values=pd.to_numeric(g[column],errors='coerce').dropna() if column in g.columns else pd.Series(dtype=float)
        # Repeats: select highest detected proxy score (published baseline policy).
        prediction=int(values.max()) if len(values) else None
        repetitions=(
            int((pd.to_numeric(g['kinematic_proxy_score'],errors='coerce') >= 2).sum())
            if activity=='Trunk stability push-up' else len(g)
        )
        rises_detected=(
            int(g['rise_detected'].sum())
            if activity=='Trunk stability push-up' else None
        )
        reference=REFERENCE.get((subject,activity,side if activity=='ASLR' else condition))
        assessment_prediction=(
            pushup_assessment_scores.get(subject)
            if activity=='Trunk stability push-up' else None
        )
        comparison_prediction=(
            assessment_prediction
            if activity=='Trunk stability push-up' and reference is not None
            else prediction
        )
        status=(
            (
                'KINEMATIC PROXY ONLY; stationary leg manually verified non-neutral; '
                'proxy capped at 1; pain unassessed'
                if g['stationary_leg_neutrality'].eq('NOT NEUTRAL').any() else
                'KINEMATIC PROXY ONLY; stationary-leg neutrality manually verified; pain unassessed'
                if g['stationary_leg_neutrality'].eq('NEUTRAL').all() else
                'KINEMATIC PROXY ONLY; stationary-leg neutrality unverified; pain unassessed'
            ) if activity=='ASLR' else
            'KINEMATIC PROXY, NOT OFFICIAL FMS SCORE' if prediction is not None
            else 'UNSCORED'
        )
        results.append(dict(subject=subject,activity=activity,condition=condition,side=side,
          repetitions_detected=repetitions,rises_detected=rises_detected,
          kinematic_proxy_score=prediction,professor_score=reference,
          assessment_proxy_score=assessment_prediction,
          agreement=('UNSCORED' if comparison_prediction is None or reference is None else
                     ('MATCH' if comparison_prediction==reference else 'MISMATCH')),
          status=status))
    summary=pd.DataFrame(results)
    summary.to_csv(args.out/'raw_condition_summary.csv',index=False)
    print('\nRAW-DATA PROXY RESULTS (NOT OFFICIAL FMS SCORES)')
    print(summary.to_string(index=False))
    print('\nSaved to',args.out.resolve())

if __name__=='__main__':main()
