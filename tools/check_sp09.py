"""Compare Sprocket's two SP09 branches against the installed statement lists."""
import argparse
import re
from pathlib import Path
import sqlite3


def missing(root):
    with sqlite3.connect((root / 'game.sqlite').resolve().as_uri() + '?mode=ro', uri=True) as db:
        lists = {name for name, in db.execute(
            "SELECT name FROM objects WHERE stream=269 AND kind='PlugInModifier'")}
        statements = {}
        with (root / 'TDTWB/TDTWB2.MPX').open('rb') as f:
            for obj, end in db.execute(
                    "SELECT id,end FROM objects WHERE stream=269 AND name='StatementID'"):
                f.seek(end - 8)
                statements[obj] = f.read(7).decode('ascii')
    return {k: v for k, v in statements.items() if v not in lists}


def check(path, row):
    log = path.read_text(errors='replace')
    start = log.index("'Scene Started' to 5ccfb 'SP09'")
    end = log.index("'Scene Started' to 10a631 'SP19'", start)
    log.index("'Scene Started' to 50263 'SP10'", end)
    window = log[start:end]
    clicks = list(re.finditer(r"'Mouse Up' to \w+ 'response(\d)'", window))
    if len(clicks) < row or clicks[0][1] != str(row):
        raise ValueError(f"{path} expected reply {row} and any required follow-up")
    warnings = window[clicks[0].end():].count("error in (1c6b9 ")
    print(path, 'reply', row, 'count warnings', warnings, 'reached SP19 and SP10')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('first', type=Path)
    parser.add_argument('second', type=Path)
    parser.add_argument('--work', type=Path, default=Path('work'))
    args = parser.parse_args()
    print('Missing sequences', missing(args.work))
    check(args.first, 1)
    check(args.second, 2)
