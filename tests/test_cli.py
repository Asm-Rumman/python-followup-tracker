import pytest

from followup.cli import main


@pytest.fixture
def db(tmp_path, monkeypatch):
    monkeypatch.setenv("FOLLOWUP_TODAY", "2027-01-10")
    return ["--db", str(tmp_path / "t.db")]


def test_full_flow(db, capsys):
    assert main(db + ["add-case", "Household A", "Teknaf", "--priority", "high"]) == 0
    assert "First visit #1 planned for 2027-01-10" in capsys.readouterr().out
    assert main(db + ["complete", "1", "--notes", "ok"]) == 0
    assert "Next visit #2 planned for 2027-01-17" in capsys.readouterr().out
    assert main(db + ["upcoming", "--days", "10"]) == 0
    assert "Household A" in capsys.readouterr().out
    assert main(db + ["summary"]) == 0
    assert "Completion rate: 100.0%" in capsys.readouterr().out


def test_overdue_listing(db, capsys):
    main(db + ["add-case", "Late", "Ukhia", "--first-due", "05/01/2027"])
    capsys.readouterr()
    main(db + ["overdue"])
    assert "5 day(s) late" in capsys.readouterr().out


def test_nothing_overdue(db, capsys):
    main(db + ["overdue"])
    assert "Nothing overdue." in capsys.readouterr().out


def test_errors_return_one(db, capsys):
    assert main(db + ["complete", "99"]) == 1
    assert "does not exist" in capsys.readouterr().err
    assert main(db + ["add-case", "A", "Teknaf", "--first-due", "soon"]) == 1
    assert "Invalid date" in capsys.readouterr().err


def test_bad_priority_exits_with_usage_error(db):
    with pytest.raises(SystemExit):
        main(db + ["add-case", "A", "Teknaf", "--priority", "urgent"])


def test_import_skips_bad_rows(db, capsys):
    assert main(db + ["import", "data/sample_cases.csv"]) == 0
    out = capsys.readouterr().out
    assert "Imported 4 case(s)." in out
    assert "Skipped line 6" in out and "Skipped line 7" in out


def test_import_missing_file(db, capsys):
    assert main(db + ["import", "no-such.csv"]) == 1
    assert "Error" in capsys.readouterr().err


def test_import_missing_columns(db, tmp_path, capsys):
    bad = tmp_path / "bad.csv"
    bad.write_text("name,village\nA,B\n")
    assert main(db + ["import", str(bad)]) == 1
    assert "missing column" in capsys.readouterr().err


def test_export_and_close(db, capsys):
    main(db + ["add-case", "A", "Teknaf"])
    main(db + ["close", "1"])
    assert "1 planned visit(s) cancelled" in capsys.readouterr().out.splitlines()[-1]
    main(db + ["export"])
    assert "cancelled" in capsys.readouterr().out
