from app.services.dedup_service import DedupService


def test_dedup_generates_stable_key():
    svc = DedupService()
    assert svc.build_key('A', 'B') == svc.build_key('A', 'B')
