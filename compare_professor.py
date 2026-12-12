"""Replicate the comparison of the three FMS exercises performed in the lab, using current
metrics for push-ups (based on the raw data found in the 'data' folder), and
compare this with the instrctor's reference scores.

ASLR and squat measurements are derived from data stored in 'data'; push-up scores are recomputed from Motive CSV file.
The observation of neutrality during the ASLR -verified manually- serves as an explicit input for the score calculation.
To performa a full re-anakysis of the raw data, run 'python run_raw.py --input data'.
"""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pushup
import aslr

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'results'

def aslr_proxy(ratio, stationary_leg_neutral=None):
    """Map a saved ankle-projection ratio to a provisional ASLR proxy.

    Ratios below 0.5 map to a score of 3, through 1.0 map to a score of 2, and above 1.0 map to a score of 1.
    A manually confirmed non-neutral stationary leg caps that value at 1.
    """
    if pd.isna(ratio): return float('nan')
    score=3 if ratio < .5 else (2 if ratio <= 1 else 1)
    return aslr.adjust_for_stationary_leg(score,stationary_leg_neutral)

def squat_proxy(knee_angle):
    """Apply the exploratory modified-squat knee-angle cutoff to saved data.

    Returns 2 at or below 90 degrees and 1 above it; missing values remain
    unscored. This cutoff is a project proxy, not an official FMS rule.
    """
    if pd.isna(knee_angle): return float('nan')
    return 2 if knee_angle<=90 else 1


def raw_pushup_assessment_proxies():
    """Analyze the four push-up CSVs for Marianne and Elizabeth and combine standard/modified proxies.

    Raises FileNotFoundError if a required recording is missing. Returns a
    subject-keyed dictionary containing the assessment proxy and reason text.
    """
    data_dir=ROOT/'data'
    plots_dir=ROOT/'raw_results'/'plots'
    plots_dir.mkdir(parents=True,exist_ok=True)
    assessments={}
    stems={'standard':'trunk-stability-push-up','modified':'trunk-stability-push-up-mod'}
    for subject in ('Elizabeth','Marianne'):
        condition_scores={}
        reasons=[]
        for condition,stem in stems.items():
            path=data_dir/f'{subject.lower()}-{stem}.csv'
            if not path.is_file():
                raise FileNotFoundError(
                    f'Missing push-up recording {path}; place the four push-up CSVs in data.'
                )
            rows=pushup.evaluate(path,subject,condition,plots_dir)
            values=pd.to_numeric(
                pd.DataFrame(rows)['kinematic_proxy_score'],errors='coerce'
            ).dropna()
            condition_scores[condition]=int(values.max()) if len(values) else None
            reasons.extend(
                row['score_reason'] for row in rows
                if row.get('score_reason')
            )
        assessments[subject]={
            'score':pushup.assessment_score(
                condition_scores['standard'],condition_scores['modified']
            ),
            'reason':'; '.join(dict.fromkeys(reasons)),
        }
    return assessments


def main():
    """Rebuild the comparison CSVs, compensation summary, and chart.

    ASLR and squat features are replayed from saved measurements, while push-up
    proxies are recomputed from Motive recordings. The professor's numeric
    scores are comparison labels; the manually reviewed ASLR neutrality status
    is separately used as an explicit scoring input.
    """
    OUT.mkdir(exist_ok=True)
    pushup_scores=raw_pushup_assessment_proxies()
    historical=pd.read_csv(ROOT/'first_analysis_saved_measurements.csv')
    bilateral=pd.read_csv(ROOT/'archived_bilateral_aslr_measurements.csv')
    # Summarize earlier rep-level stationary-leg measurements, without altering scoring.
    bilateral['side_key']=bilateral['side'].str.casefold()
    summaries=[]
    for (subject,side),group in bilateral.groupby(['subject','side_key']):
        summaries.append(dict(subject=subject,side_key=side,
            reps_checked=len(group),
            max_stationary_knee_change_deg=group['stationary_knee_change_deg_p95'].max(),
            max_stationary_knee_vertical_mm=group['stationary_knee_vertical_mm_p95'].max(),
            max_stationary_hip_change_deg=group['stationary_hip_change_deg_p95'].max(),
            max_stationary_ankle_vertical_mm=group['stationary_ankle_vertical_mm_p95'].max(),
            compensation_review=('REVIEW' if group['flags'].notna().any() else 'NO_THRESHOLD_FLAG')))
    bsummary=pd.DataFrame(summaries)
    historical['side_key']=historical['side'].str.casefold()
    df=historical.merge(bsummary,how='left',on=['subject','side_key'],validate='many_to_one')
    df['stationary_leg_neutrality']=df.apply(
        lambda r: (
            'NOT NEUTRAL'
            if aslr.MANUAL_STATIONARY_LEG_NEUTRALITY.get(
                (r.subject,r.side_key)
            ) is False else
            'NEUTRAL'
            if aslr.MANUAL_STATIONARY_LEG_NEUTRALITY.get(
                (r.subject,r.side_key)
            ) is True else
            'UNVERIFIED'
        ) if r.assessment=='Active straight-leg raise' else 'NOT APPLICABLE',
        axis=1,
    )
    def calculate(r):
        """Select the applicable provisional scoring rule for one table row."""
        if r.assessment=='Active straight-leg raise':
            return aslr_proxy(
                r.projection_ratio,
                aslr.MANUAL_STATIONARY_LEG_NEUTRALITY.get(
                    (r.subject,r.side_key)
                ),
            )
        if r.assessment=='Deep squat' and r.condition=='modified':return squat_proxy(r.minimum_knee_angle_proxy_deg)
        if r.assessment=='Trunk stability push-up':return pushup_scores[r.subject]['score']
        return float('nan')
    df['review_adjusted_proxy']=df.apply(calculate,axis=1)
    df['comparison']=df.apply(lambda r:'NOT SCORED' if pd.isna(r.review_adjusted_proxy) else
                 ('MATCH' if int(r.review_adjusted_proxy)==int(r.professor_score) else 'MISMATCH'),axis=1)
    aslr_rows=df.assessment=='Active straight-leg raise'
    pushup_rows=df.assessment=='Trunk stability push-up'
    df.loc[aslr_rows,'algorithm_score']=df.loc[aslr_rows,'review_adjusted_proxy']
    df.loc[pushup_rows,'algorithm_score']=df.loc[pushup_rows,'review_adjusted_proxy']
    df.loc[aslr_rows,'method']=(
        'Saved ankle-projection proxy; manually verified non-neutral stationary leg caps score at 1'
    )
    df.loc[pushup_rows,'method']=(
        'Raw Motive kinematic proxy: torso rise, lowering, and bilateral elbow extension; '
        'challenge level inferred from standard/modified condition'
    )
    df.loc[pushup_rows,'score_status']=df.loc[pushup_rows,'subject'].map(
        lambda subject: (
            'KINEMATIC PROXY ONLY: '
            + pushup_scores[subject]['reason']
            + '; pain not assessed'
        )
    )
    df.loc[pushup_rows,'match']=df.loc[pushup_rows,'comparison'].map(
        {'MATCH':'Match','MISMATCH':'Mismatch','NOT SCORED':'Not scored'}
    )
    df['compensation_status']=df.apply(lambda r:
        ('MANUALLY VERIFIED NON-NEUTRAL - ASLR proxy capped at 1'
         if r.assessment=='Active straight-leg raise'
         and r.stationary_leg_neutrality=='NOT NEUTRAL' else
         'MANUAL REVIEW REQUIRED - stationary-leg neutrality is not confirmed'
         if pd.isna(r.get('compensation_review')) else
         ('MANUAL REVIEW REQUIRED - experimental threshold flag; confirm visually'
          if r.compensation_review=='REVIEW' else
          'MANUAL REVIEW REQUIRED - no experimental threshold flag; neutrality still unconfirmed'))
        if r.assessment=='Active straight-leg raise' else
        'NOT APPLICABLE',axis=1)
    df['aslr_complete_score_status']=df.apply(lambda r:
        ('KINEMATIC PROXY ONLY: stationary leg manually verified non-neutral; '
         'proxy capped at 1; pain unassessed'
         if r.stationary_leg_neutrality=='NOT NEUTRAL' else
         'KINEMATIC PROXY ONLY: manual review required for stationary-leg neutrality and pain')
         if r.assessment=='Active straight-leg raise' else
         'PROXY ONLY: not official FMS score' if r.assessment=='Deep squat' else
         'KINEMATIC PROXY ONLY: push-up CSV analysis; professor score not used as input'
         if r.assessment=='Trunk stability push-up' else 'UNSCORED',axis=1)
    df.loc[aslr_rows,'score_status']=df.loc[aslr_rows,'aslr_complete_score_status']
    df.loc[aslr_rows,'match']=df.loc[aslr_rows,'comparison'].map(
        {'MATCH':'Match','MISMATCH':'Mismatch','NOT SCORED':'Not scored'}
    )
    df['reference_only_professor_score']=df['professor_score']
    df.to_csv(OUT/'original_scores_with_stationary_leg_review.csv',index=False)
    bsummary.to_csv(OUT/'stationary_leg_compensation_summary.csv',index=False)
    fig,ax=plt.subplots(figsize=(11,5.5),layout='constrained')
    names=[f"{r.subject} | {r.side if r.assessment=='Active straight-leg raise' else r.assessment.replace('Trunk stability push-up','Push-up').replace('Deep squat','Squat')}" for r in df.itertuples()]
    ys=list(range(len(df)))
    ax.barh([y-.18 for y in ys],[v for v in df.professor_score],height=.36,label='Professor reference',color='#345d86')
    predictions=df.review_adjusted_proxy.fillna(0).to_list()
    ax.barh([y+.18 for y in ys],predictions,height=.36,label='Reviewed provisional proxy',color='#db914d')
    for y, pred in enumerate(df.review_adjusted_proxy):
        if pd.isna(pred):ax.text(.08,y+.18,'Not scored',va='center',fontsize=9)
    ax.set_yticks(ys,names);ax.invert_yaxis();ax.set_xlim(0,3.3);ax.set_xticks([0,1,2,3]);ax.set_xlabel('FMS score / provisional proxy');ax.set_title('Original scoring comparison (not calibrated to professor scores)');ax.legend();ax.grid(axis='x',alpha=.18)
    fig.savefig(OUT/'original_professor_comparison.png',dpi=160);plt.close(fig)
    matched=(df.comparison=='MATCH').sum();scored=df.review_adjusted_proxy.notna().sum()
    print(df[['subject','assessment','side','professor_score','review_adjusted_proxy','comparison','compensation_status']].to_string(index=False))
    print(f'\nReviewed provisional proxy agreement: {matched}/{scored}; unscored: {len(df)-scored}.')
    print('Experimental movement flags remain review-only; explicit manual neutrality annotations cap ASLR proxies.')
    print('Professor numeric scores remain reference labels; the qualitative neutrality annotation is a separate scoring input.')
    print('Saved outputs in:',OUT)

if __name__=='__main__':main()
