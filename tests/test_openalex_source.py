import importlib.util
import json
from pathlib import Path
import sys
from unittest.mock import Mock

import pytest
import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
import openalex_source as oa


def load_stage(filename):
    name = filename.replace('.', '_')
    spec = importlib.util.spec_from_file_location(name, ROOT / 'src' / filename)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def work(wid='W1', doi='https://doi.org/10.1234/ABC'):
    return {'id': 'https://openalex.org/' + wid, 'title': 'A scientific discovery',
            'doi': doi, 'publication_date': '2026-12-01',
            'abstract_inverted_index': {'Scientific': [0], 'discovery': [1]},
            'authorships': [{'author': {'display_name': 'Alice'}}],
            'primary_location': {'source': {'display_name': 'Science'},
                                 'landing_page_url': 'https://publisher.test/article'},
            'open_access': {'is_oa': False}}


def test_conversion_preserves_metadata_and_closed_access():
    paper = oa.convert_paper(work())
    assert paper['doi'] == 'https://doi.org/10.1234/ABC'
    assert paper['journal'] == 'Science'
    assert paper['authors'] == ['Alice']
    assert paper['published'] == '2026-12-01'
    assert paper['abstract'] == 'Scientific discovery'
    assert paper['is_oa'] is False
    assert paper['pdf_url'] == ''


def test_pdf_requires_open_location():
    row = work()
    row['best_oa_location'] = {'is_oa': False, 'pdf_url': 'https://closed.test/file.pdf'}
    row['locations'] = [{'is_oa': True, 'pdf_url': 'https://oa.test/file.pdf'}]
    assert oa.convert_paper(row)['pdf_url'] == 'https://oa.test/file.pdf'


def test_config_and_query_failure_isolation(tmp_path, monkeypatch):
    config = tmp_path / 'custom.yaml'
    config.write_text('subscriptions:\n  intent_profiles:\n    - tag: science\n      enabled: true\n      paper_sources: [openalex]\n      keywords:\n        - keyword: discovery\n      intent_queries:\n        - query: Find scientific discovery methods\n', encoding='utf-8')
    monkeypatch.setenv('DPR_CONFIG_FILE', str(config))
    monkeypatch.setenv('DPR_RUN_DATE', '20261128-20261207')
    monkeypatch.setenv('OPENALEX_API_KEY', 'test-key')
    monkeypatch.setattr(oa, 'ROOT_DIR', tmp_path)
    search = Mock(side_effect=[requests.Timeout('unavailable'), [None, work(), work('W2', 'doi:10.1234/abc')]])
    monkeypatch.setattr(oa, 'search_openalex', search)
    output = oa.fetch_openalex(days=10)
    papers = json.loads(output.read_text(encoding='utf-8'))
    assert len(papers) == 1
    assert search.call_count == 2
    assert search.call_args.args[1:3] == ('2026-11-28', '2026-12-07')
    assert papers[0]['source'] == 'openalex'


@pytest.mark.parametrize('filename', ['2.1.retrieval_papers_bm25.py', '2.2.retrieval_papers_embedding.py'])
def test_local_pool_preserves_openalex_fields(tmp_path, filename):
    stage = load_stage(filename)
    paper = oa.convert_paper(work())
    pool = tmp_path / 'papers.json'
    pool.write_text(json.dumps([paper]), encoding='utf-8')
    restored = stage.load_paper_pool(str(pool))[0].to_dict()
    for key in ('doi', 'journal', 'pdf_url', 'official_link', 'is_oa'):
        assert restored[key] == paper[key]


def test_cross_source_dedupe_remaps_query_hits():
    from source_backend_router import merge_pipeline_results
    a = {**oa.convert_paper(work()), 'id': 'bio1', 'source': 'biorxiv'}
    b = {**oa.convert_paper(work()), 'id': 'oa1', 'doi': 'doi:10.1234/abc'}
    result = merge_pipeline_results([
        {'papers': {'bio1': a, 'oa1': b}, 'queries': [
            {'type': 'keyword', 'tag': 'science', 'query_text': 'discovery',
             'paper_sources': ['biorxiv', 'openalex'], 'sim_scores': {
                 'bio1': {'rank': 2, 'score': 0.2}, 'oa1': {'rank': 1, 'score': 0.3}}}]}])
    assert len(result['papers']) == 1
    hits = result['queries'][0]['sim_scores']
    assert set(hits) == set(result['papers'])
    assert next(iter(hits.values())) == {'rank': 1, 'score': 0.3}


@pytest.mark.parametrize('filename', ['2.1.retrieval_papers_bm25.py', '2.2.retrieval_papers_embedding.py'])
def test_openalex_retrieval_needs_no_supabase(tmp_path, monkeypatch, filename):
    import numpy as np
    stage = load_stage(filename)
    config = {'subscriptions': {'intent_profiles': [{'tag': 'science', 'enabled': True,
              'paper_sources': ['openalex'], 'keywords': [{'keyword': 'discovery'}],
              'intent_queries': [{'query': 'scientific discovery'}]}]}}
    monkeypatch.setattr(stage, 'load_config', lambda: config)
    monkeypatch.setattr(stage, 'get_supabase_read_config', lambda c: {})
    monkeypatch.setattr(stage, 'RAW_DIR', str(tmp_path))
    monkeypatch.setenv('DPR_ENABLE_MULTI_SOURCE_RPC', '1')
    monkeypatch.setattr(stage, 'count_papers_by_date_range', Mock(side_effect=AssertionError('SQL called')))
    if 'embedding' in filename:
        class FakeFilter:
            def __init__(self, **kwargs):
                self.model = Mock()
                self.model.encode.side_effect = lambda texts, **kw: np.tile([1., 0.], (len(texts), 1))
            def filter(self, items, queries):
                return {'embeddings': np.tile([1., 0.], (len(items), 1))}
        monkeypatch.setattr(stage, 'EmbeddingCoarseFilter', FakeFilter)
        monkeypatch.setattr(stage, 'hydrate_query_embeddings_from_config', lambda **kw: {})
    (tmp_path / 'openalex_candidates.json').write_text(json.dumps([oa.convert_paper(work())]), encoding='utf-8')
    raw = tmp_path / 'arxiv.json'
    raw.write_text('[]', encoding='utf-8')
    output = tmp_path / 'result.json'
    monkeypatch.setattr(sys, 'argv', ['stage', '--input', str(raw), '--output', str(output), '--top-k', '10'])
    stage.main()
    result = json.loads(output.read_text(encoding='utf-8'))
    assert len(result['papers']) == 1
    assert result['papers'][0]['journal'] == 'Science'
    assert result['queries'][0]['sim_scores']


@pytest.mark.parametrize('glance_only', [False, True])
def test_closed_access_uses_abstract_without_pdf_request(tmp_path, monkeypatch, glance_only):
    gen = load_stage('6.generate_docs.py')
    paper = oa.convert_paper(work())
    monkeypatch.setattr(gen, 'create_llm_client', lambda: None)
    monkeypatch.setattr(gen, 'ensure_text_content', Mock(side_effect=AssertionError('DOI must not be fetched as PDF')))
    monkeypatch.setattr(gen, 'translate_title_and_abstract_to_zh', lambda *a, **kw: ('科学发现', '中文摘要'))
    monkeypatch.setattr(gen, 'generate_glance_overview', lambda *a, **kw: '')
    gen.process_paper(paper, 'deep', '20261207', str(tmp_path), glance_only=glance_only)
    assert paper['_effective_section'] == 'quick'
    page = next(tmp_path.rglob('*.md')).read_text(encoding='utf-8')
    assert '中文摘要' in page
    assert 'journal:' in page
    assert '\npdf:' not in page


def test_skip_arxiv_fetch_when_only_openalex_is_selected():
    main = load_stage('main.py')
    config = {'subscriptions': {'intent_profiles': [{'tag': 'science', 'enabled': True,
        'paper_sources': ['openalex'], 'keywords': [{'keyword': 'discovery'}]}]}}
    assert main.should_skip_fetch(config) is True


def test_search_retries_transient_failure_without_changing_query(monkeypatch):
    session = Mock()
    response = Mock(status_code=200)
    response.json.return_value = {'results': [work()]}
    session.get.side_effect = [requests.Timeout(), response]
    monkeypatch.setattr(oa.time, 'sleep', lambda s: None)
    assert oa.search_openalex('scientific discovery', '2026-12-01', '2026-12-07', session) == [work()]
    assert session.get.call_count == 2
    assert session.get.call_args.kwargs['params']['search'] == 'scientific discovery'


def test_missing_key_clears_previous_candidates(tmp_path, monkeypatch):
    monkeypatch.setattr(oa, 'ROOT_DIR', tmp_path)
    monkeypatch.delenv('OPENALEX_API_KEY', raising=False)
    monkeypatch.setenv('DPR_RUN_DATE', '20261207')
    monkeypatch.setattr(oa, 'load_config_with_source_migration', lambda *a, **kw: {})
    monkeypatch.setattr(oa, 'build_pipeline_inputs', lambda c: {'bm25_queries': [
        {'tag': 'science', 'query_text': 'science', 'paper_sources': ['openalex']}]})
    candidate = tmp_path / 'archive/20261207/raw/openalex_candidates.json'
    candidate.parent.mkdir(parents=True)
    candidate.write_text('[{"id":"stale"}]', encoding='utf-8')
    oa.fetch_openalex()
    assert json.loads(candidate.read_text(encoding='utf-8')) == []


def test_rrf_keeps_metadata_and_deduplicates_across_lanes(tmp_path, monkeypatch):
    stage = load_stage('2.3.retrieval_papers_rrf.py')
    a, b = oa.convert_paper(work()), oa.convert_paper(work('W2'))
    a['tags'] = b['tags'] = ['query:science']
    paths = []
    for index, paper in enumerate([a, b]):
        payload = {'papers': [paper], 'queries': [{'type': 'intent_query', 'tag': 'science',
            'paper_tag': 'query:science', 'query_text': 'discovery',
            'sim_scores': {paper['id']: {'rank': 1, 'score': 1}}}]}
        path = tmp_path / f'lane{index}.json'
        path.write_text(json.dumps(payload), encoding='utf-8')
        paths.append(str(path))
    output = tmp_path / 'rrf.json'
    monkeypatch.setattr(sys, 'argv', ['rrf', '--bm25-input', paths[0], '--embedding-input', paths[1], '--output', str(output)])
    stage.main()
    result = json.loads(output.read_text(encoding='utf-8'))
    assert len(result['papers']) == 1
    assert result['papers'][0]['doi'] == a['doi']
    assert len(result['queries'][0]['sim_scores']) == 1


@pytest.mark.parametrize('filename', ['2.1.retrieval_papers_bm25.py', '2.2.retrieval_papers_embedding.py'])
def test_empty_candidates_do_not_reuse_old_results(tmp_path, monkeypatch, filename):
    stage = load_stage(filename)
    config = {'subscriptions': {'intent_profiles': [{'tag': 'science', 'paper_sources': ['openalex'],
        'keywords': [{'keyword': 'science'}], 'intent_queries': [{'query': 'scientific discovery'}]}]}}
    monkeypatch.setattr(stage, 'load_config', lambda: config)
    monkeypatch.setattr(stage, 'get_supabase_read_config', lambda c: {})
    monkeypatch.setattr(stage, 'RAW_DIR', str(tmp_path))
    if 'embedding' in filename:
        monkeypatch.setattr(stage, 'hydrate_query_embeddings_from_config', lambda **kw: {})
    raw = tmp_path / 'raw.json'
    raw.write_text('[]', encoding='utf-8')
    output = tmp_path / 'result.json'
    output.write_text('{"papers":[{"id":"stale"}]}', encoding='utf-8')
    monkeypatch.setattr(sys, 'argv', ['stage', '--input', str(raw), '--output', str(output)])
    stage.main()
    assert json.loads(output.read_text(encoding='utf-8'))['papers'] == []
