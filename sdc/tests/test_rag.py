from sdc.rag.retriever import LocalSopRetriever


def test_retrieves_cited_sop_section():
    hits = LocalSopRetriever().retrieve("ssi mismatch custodian BIC differs")
    assert hits[0].document == "SOP-01-ssi-mismatch.md"
    assert hits[0].section


def test_no_hits_for_unrelated_query():
    assert LocalSopRetriever().retrieve("zzz qqq") == []
