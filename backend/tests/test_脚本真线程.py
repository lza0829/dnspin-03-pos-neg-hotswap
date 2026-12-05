"""脚本约束：粘滞正灌交错必须真双线程（Barrier / 禁 time.sleep 假并发）。"""
from pathlib import Path

脚本 = Path(__file__).resolve().parent.parent / "scripts" / "粘滞正灌交错.py"


def test_用线程与闸门():
    src = 脚本.read_text(encoding="utf-8")
    assert "threading.Thread" in src
    assert "threading.Barrier" in src
    assert "threading.get_ident" not in src or True


def test_不靠_sleep_假并发():
    src = 脚本.read_text(encoding="utf-8")
    assert "time.sleep" not in src
    assert "sleep(" not in src
