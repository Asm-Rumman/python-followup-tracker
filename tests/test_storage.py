from datetime import date

from followup.storage import Storage


def test_case_roundtrip():
    s = Storage(":memory:")
    case = s.add_case("A", "Teknaf", "high")
    assert s.get_case(case.id).name == "A"
    assert s.get_case(999) is None


def test_list_cases_filters_by_village_and_active():
    s = Storage(":memory:")
    a = s.add_case("A", "Teknaf", "high")
    s.add_case("B", "Ukhia", "low")
    s.deactivate_case(a.id)
    assert [c.name for c in s.list_cases()] == ["B"]
    assert [c.name for c in s.list_cases(active_only=False)] == ["A", "B"]
    assert [c.name for c in s.list_cases(village="ukhia")] == ["B"]


def test_visit_update_and_order():
    s = Storage(":memory:")
    c = s.add_case("A", "Teknaf", "high")
    late = s.add_visit(c.id, date(2027, 2, 1))
    early = s.add_visit(c.id, date(2027, 1, 1))
    assert [v.id for v in s.list_visits()] == [early.id, late.id]
    s.update_visit(early.id, "done", date(2027, 1, 2), "ok")
    got = s.get_visit(early.id)
    assert got.status == "done" and got.done_on == date(2027, 1, 2) and got.notes == "ok"
    assert [v.id for v in s.list_visits(status="planned")] == [late.id]


def test_file_database_persists(tmp_path):
    path = str(tmp_path / "t.db")
    s = Storage(path)
    s.add_case("A", "Teknaf", "low")
    s.close()
    assert len(Storage(path).list_cases()) == 1
