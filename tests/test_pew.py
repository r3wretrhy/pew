import os

import pew

import pytest

@pytest.mark.skipif(os.environ.get('NIX'), reason='Needed only outside of Nix')
def test_current_pew():
    "Sometimes the tox test runner won't pick up the correct/current project"
    assert not pew.__file__.startswith('/nix')


def test_showvirtualenv_narrow_terminal(monkeypatch, tmp_path, capsys):
    site = tmp_path / 'site-packages'
    site.mkdir()
    (site / 'alpha-1.0.dist-info').mkdir()
    (site / 'beta-2.0.dist-info').mkdir()

    monkeypatch.setattr(pew.pew, 'workon_home', tmp_path)
    monkeypatch.setattr(pew.pew, 'get_terminal_size', lambda: (10, 24))
    monkeypatch.setattr(pew.pew, 'sitepackages_dir', lambda env: site)
    monkeypatch.setattr(
        pew.pew, 'invoke',
        lambda *a, **kw: pew._utils.Result(0, 'Python 3.13.0', ''),
    )

    pew.pew.showvirtualenv('very-long-virtualenv-name')
    out = capsys.readouterr().out
    assert 'very-long-virtualenv-name: Python 3.13.0' in out
    assert 'alpha' in out and 'beta' in out


def test_showvirtualenv_respects_terminal_width(monkeypatch, tmp_path, capsys):
    site = tmp_path / 'site-packages'
    site.mkdir()
    for name in ('alpha', 'beta', 'gamma', 'delta'):
        (site / f'{name}-1.0.dist-info').mkdir()

    monkeypatch.setattr(pew.pew, 'workon_home', tmp_path)
    monkeypatch.setattr(pew.pew, 'get_terminal_size', lambda: (30, 24))
    monkeypatch.setattr(pew.pew, 'sitepackages_dir', lambda env: site)
    monkeypatch.setattr(
        pew.pew, 'invoke',
        lambda *a, **kw: pew._utils.Result(0, 'Python 3.13.0', ''),
    )

    pew.pew.showvirtualenv('myenv12345678')  # l = 15, columns - l = 15 <= l
    lines = [line for line in capsys.readouterr().out.splitlines()[1:] if line.strip()]
    assert lines
    assert all(len(line) <= 30 for line in lines)
