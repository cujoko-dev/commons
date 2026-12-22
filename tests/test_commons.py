from pathlib import Path

import pytest

from cjk_commons.settings import (
    OrderedDictMergeException,
    get_attribute,
    get_path_attribute,
    get_settings,
    merge,
)
from cjk_commons.zip import extract_from_zip, write_to_zip


def test_missing_settings_return_empty_dict(tmp_path, monkeypatch):
    monkeypatch.setattr("cjk_commons.settings.user_data_dir", lambda *a, **kw: tmp_path)
    assert get_settings(tmp_path / "missing.yaml") == {}


def test_settings_fall_back_to_user_directory(tmp_path, monkeypatch):
    monkeypatch.setattr("cjk_commons.settings.user_data_dir", lambda *a, **kw: tmp_path)
    (tmp_path / "settings.yaml").write_text("value: 42\n", encoding="utf-8")
    assert get_settings(tmp_path / "other" / "settings.yaml", app_name="demo") == {
        "value": 42
    }


def test_settings_precedence_for_values_and_paths(tmp_path):
    kwargs = {"name": "cli", "path": tmp_path}
    settings = {"name": "config", "path": str(tmp_path.parent)}
    assert get_attribute(kwargs, "name", settings, "name") == "config"
    assert get_path_attribute(kwargs, "path", settings, "path") == tmp_path
    assert get_path_attribute({}, "path", settings, "path") == tmp_path.parent


def test_get_settings_3():
    assert isinstance(get_settings(Path("tests/data/settings.yaml")), dict)


def test_merge_1():
    a = {"a": 1}
    b = {"a": 1}

    assert isinstance(merge(a, b), dict)


def test_merge_2():
    a = {"a": 1}
    b = {"a": 2}

    with pytest.raises(OrderedDictMergeException):
        merge(a, b)


def test_merge_nested_dictionaries():
    a = {"b": {"a": 1}}
    b = {"b": {"b": 2}}
    assert merge(a, b) == {"b": {"a": 1, "b": 2}}


def test_merge_reports_nested_conflict():
    with pytest.raises(OrderedDictMergeException, match=r"Conflict at 'b\.a'"):
        merge({"b": {"a": 1}}, {"b": {"a": 2}})


def test_extract_from_zip(tmpdir):
    temp_dir_path = Path(tmpdir)
    extract_from_zip(Path("tests/data/test.zip"), temp_dir_path)

    assert Path(temp_dir_path, "test.txt").is_file()


def test_write_to_zip_1(tmpdir):
    temp_dir_path = Path(tmpdir)
    write_to_zip(Path(temp_dir_path, "test.zip"), Path("tests/data/test.txt"))

    assert Path(temp_dir_path, "test.zip").is_file()


def test_write_to_zip_2(tmpdir):
    temp_dir_path = Path(tmpdir)
    write_to_zip(Path(temp_dir_path, "test.zip"), Path("tests/data/test"))

    assert Path(temp_dir_path, "test.zip").is_file()
