"""Add local Phase 3 evidence views without changing earlier application code."""
from __future__ import annotations

import html
import json
from flask import abort, render_template_string, request
from yelplens.common import read_json
from yelplens.dashboard import PAGES as OLD_PAGES, TEMPLATE, create_app as legacy_app
from .core import OUT

PAGES = [
    ('p3_encoders', 'Cross-encoder comparison'),
    ('p3_adaptation', 'Encoder adaptation'),
    ('p3_neutral', 'Three-star proxy errors'),
    ('p3_topics', 'Full BERTopic comparison'),
    ('p3_temporal', 'Temporal topic alignment'),
    ('p3_efficiency', 'Accuracy and CPU efficiency'),
    ('p3_reliability', 'Calibration and selective risk'),
    ('p3_business', 'Targeted business sensitivity'),
    ('p3_hypotheses', 'Final hypothesis status'),
    ('p3_evidence', 'Evidence and limitations'),
]

_form_start = TEMPLATE.index('<div class="card"><form>')
_form_end = TEMPLATE.index('</form></div>', _form_start) + len('</form></div>')
PHASE3_TEMPLATE = TEMPLATE[:_form_start] + TEMPLATE[_form_end:]


def load(name: str):
    """Load a completed local JSON artifact; never fill missing results."""
    path = OUT / (name + '.json')
    return read_json(path) if path.exists() else None


def table(rows: list[dict], columns: list[str] | None = None) -> str:
    import pandas as pd
    if not rows:
        return '<p>No completed rows are available for these filters.</p>'
    frame = pd.DataFrame(rows)
    if columns:
        frame = frame[[c for c in columns if c in frame]]
    for column in frame:
        frame[column] = frame[column].map(
            lambda v: json.dumps(v, ensure_ascii=True) if isinstance(v, (dict, list)) else v
        )
    return frame.to_html(index=False, escape=True, float_format=lambda x: f'{x:.6f}')


def details(value) -> str:
    return '<pre>' + html.escape(json.dumps(value, indent=2, ensure_ascii=True)) + '</pre>'


def view(page: str, args) -> str:
    """Render evidence with explicit cohort, representation and execution status."""
    import pandas as pd
    import plotly.express as px
    group = args.get('group', 'new_restaurants_exploratory')
    encoder = args.get('encoder', '')
    if group not in ['new_restaurants_exploratory', 'inspected_temporal', 'inspected_unseen_restaurants']:
        abort(400)
    if encoder not in ['', 'minilm', 'e5', 'bge', 'lexical']:
        abort(400)
    if page in ['p3_encoders', 'p3_adaptation', 'p3_neutral', 'p3_efficiency']:
        evidence = load('final_assessment')
        if evidence is None:
            development = [load(a + '_frozen_head_development') for a in ['minilm', 'e5', 'bge']]
            return '<p>Final assessment is not complete. The following are development evidence only.</p>' + details(development)
        rows = [r for r in evidence['results'] if r['group'] == group and (not encoder or r['encoder'] == encoder)]
        experiment = {'p3_encoders': 'frozen', 'p3_adaptation': 'adapted', 'p3_neutral': 'neutral256'}.get(page)
        if experiment:
            rows = [r for r in rows if r['experiment'] == experiment]
        text = '<p>Stars are noisy sentiment proxies. New-restaurant replication is below its planned minimum. Previously inspected cohorts are exploratory. Neutral-class experiments use a different token limit from the cross-encoder study.</p>'
        columns = ['model', 'encoder', 'training_n', 'seed', 'n', 'restaurants', 'macro_f1', 'balanced_accuracy', 'per_class_f1', 'nll', 'brier', 'ece', 'worst_quarter_macro_f1']
        text += table(rows, columns)
        if rows and page != 'p3_efficiency':
            frame = pd.DataFrame(rows)
            text += px.box(frame, x='encoder', y='macro_f1', points='all', hover_data=['model'], title='Individual trial results; seed variation is not a sampling interval').to_html(full_html=False, include_plotlyjs=True)
        if page == 'p3_efficiency':
            text += '<p>End-to-end encoding and classifier-head timings are separate. Shared-laptop timings are observational profiles, not dedicated hardware microbenchmarks.</p>'
            for alias in ['minilm', 'e5', 'bge']:
                for name in [alias + '_study_encoding', alias + '_frozen_head_development']:
                    value = load(name)
                    if value is not None:
                        text += '<h3>' + html.escape(name) + '</h3>' + details(value)
            efficiency = load('accuracy_efficiency')
            if efficiency is not None:
                text += table(efficiency['rows'])
                frame = pd.DataFrame(efficiency['rows'])
                if not frame.empty:
                    text += px.scatter(frame, x='estimated_total_ms_per_review', y='macro_f1', color='encoder', symbol='pareto_frontier', hover_data=['head'], title='Descriptive accuracy-efficiency frontier; shared-laptop profiles').to_html(full_html=False, include_plotlyjs=True)
        return text
    names = {
        'p3_topics': ['full_topic_benchmark', 'bertopic_parameter_selection'],
        'p3_temporal': ['advanced_temporal_topics', 'temporal_alignment_freeze'],
        'p3_business': ['business_sensitivity', 'business_encoder_sensitivity'],
        'p3_evidence': ['final_independent_verification', 'independent_verification', 'sharing_audit'],
    }
    if page == 'p3_hypotheses':
        evidence = load('final_assessment')
        return table(evidence['hypotheses']) + details(evidence['primary_contrasts']) if evidence else '<p>Unavailable: final assessment has not finished.</p>'
    if page == 'p3_reliability':
        evidence = load('final_reliability')
        if evidence is None:
            return '<p>Unavailable: final reliability assessment has not finished.</p>'
        rows = [r for r in evidence['results'] if r['group'] == group and (not encoder or r['encoder'] == encoder)]
        text = '<p>Operating thresholds were selected on calibration data. Risk-target curve summaries are descriptive, not deployable test-selected thresholds. Inspect class-specific rejection rates.</p>'
        text += table(rows, ['model', 'method', 'n', 'coverage', 'selective_error', 'full_error', 'aurc', 'classwise'])
        if rows:
            chosen = rows[:12]
            points = [{'model': r['model'] + '/' + r['method'], **p} for r in chosen for p in r['curve']]
            text += px.line(pd.DataFrame(points), x='coverage', y='risk', color='model', title='First twelve filtered risk-coverage curves; no model selection here').to_html(full_html=False, include_plotlyjs=True)
        return text
    chunks = []
    for name in names.get(page, []):
        value = load(name)
        chunks.append('<h3>' + html.escape(name) + '</h3>' + (details(value) if value else '<p>Unavailable: no completed local artifact.</p>'))
    if page == 'p3_evidence':
        chunks.insert(0, '<p>Human annotation is pending unless actual independent annotations are recorded. Topic coherence is not semantic ground truth. Distribution shift alone does not establish concept drift. No deployed revenue benefit is claimed. New empirical evidence stays local pending applicable sharing permission; repository privacy does not grant redistribution rights.</p>')
    return ''.join(chunks)


def create_app():
    app = legacy_app()
    @app.before_request
    def phase3_page():
        if request.path != '/' or not request.args.get('page', '').startswith('p3_'):
            return None
        page = request.args['page']
        if page not in dict(PAGES):
            abort(400)
        body = '<div class="card">' + view(page, request.args) + '</div>'
        filters = '''<div class="card"><form><input type="hidden" name="page" value="%s"><label>Evaluation cohort<select name="group"><option value="new_restaurants_exploratory">New restaurants (exploratory)</option><option value="inspected_temporal">Inspected temporal</option><option value="inspected_unseen_restaurants">Inspected unseen restaurants</option></select></label><label>Encoder<select name="encoder"><option value="">All</option><option>minilm</option><option>e5</option><option>bge</option><option>lexical</option></select></label><button>Apply</button></form></div>''' % html.escape(page)
        selected_group = request.args.get('group', 'new_restaurants_exploratory')
        selected_encoder = request.args.get('encoder', '')
        filters = filters.replace('value="' + selected_group + '">', 'value="' + selected_group + '" selected>')
        if selected_encoder:
            filters = filters.replace('<option>' + selected_encoder, '<option selected>' + selected_encoder)
        return render_template_string(PHASE3_TEMPLATE, title=dict(PAGES)[page], page=page,
            pages=OLD_PAGES + PAGES, stage='main', filterable=False, cities=[],
            status='Owner-only local evidence. Do not redistribute without applicable permission.', body=filters + body)
    @app.after_request
    def phase3_navigation(response):
        if response.mimetype == 'text/html' and request.path == '/' and not request.args.get('page', '').startswith('p3_'):
            links = ''.join('<a href="/?page=' + key + '">' + html.escape(label) + '</a>' for key, label in PAGES)
            response.set_data(response.get_data(as_text=True).replace('</nav>', links + '</nav>', 1))
        response.headers['Cache-Control'] = 'no-store'
        return response
    return app


def serve(port: int = 8501):
    create_app().run(host='127.0.0.1', port=port, debug=False)


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8501)
    options = parser.parse_args()
    if not 1024 <= options.port <= 65535:
        parser.error('Choose an unprivileged local port between 1024 and 65535')
    serve(options.port)
