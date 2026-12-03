"""Reproducible local error cohorts and explicitly heuristic diagnostics."""
import re
import numpy as np
from .common import ROOT,write_json,profile

def run(df,stage,predictions):
    records=[]
    text=df.text.str.lower()
    flags={'negation_expression':text.str.contains(r"\b(?:not|never|no)\b|n't",regex=True).to_numpy(),
        'contrast_expression':text.str.contains(r'\b(?:but|however|although|yet)\b',regex=True).to_numpy(),
        'explicit_rating_expression':df.explicit_rating.to_numpy(),'short_under30_words':(df.words<30).to_numpy(),
        'long_over150_words':(df.words>150).to_numpy(),'question_or_exclamation':df.text.str.contains(r'[!?]',regex=True).to_numpy()}
    test=(df.split=='test').to_numpy();y=df.label.to_numpy()
    with profile(stage+'_failure_audit'):
        for name in ['word_logistic','contextual_logistic','word_svm','vader']:
            if name not in predictions:continue
            pred=predictions[name][0];error=pred!=y
            for flag,values in flags.items():
                for present in [True,False]:
                    use=test&(values==present)
                    records.append({'model':name,'heuristic_flag':flag,'present':present,'n':int(use.sum()),'errors':int(error[use].sum()),'error_rate':float(error[use].mean()) if use.any() else None})
    write_json(ROOT/f'research/results/{stage}/failure_analysis.json',{'heuristic_subgroups':records,'interpretation':'Pattern associations are exploratory; they neither establish an error cause nor label sarcasm/mixed sentiment. Human annotation remains absent. Raw review examples are restricted to local annotation files.','human_annotations':0,'inter_annotator_agreement':None})
