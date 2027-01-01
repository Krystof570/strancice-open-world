"""Apply independent, checked patches to a complete Strančice offline build."""
import argparse
from pathlib import Path
from renderer import apply as rendering

HERE = Path(__file__).resolve().parent

class Patch:
    def __init__(self, source):
        self.text = source

    def replace(self, old, new):
        count = self.text.count(old)
        if count != 1:
            raise ValueError(f'Expected exactly one occurrence of {old[:140]!r}; found {count}')
        self.text = self.text.replace(old, new, 1)

    def cut(self, opening, closing, new):
        start = self.text.index(opening)
        self.replace(self.text[start:self.text.index(closing, start)], new)

    def read(self, name):
        return (HERE/name).read_text(encoding='utf-8')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--renderer-only', action='store_true')
    args = parser.parse_args()
    if args.source.resolve() == args.output.resolve():
        parser.error('Choose an output path distinct from the original build.')
    patch = Patch(args.source.read_text(encoding='utf-8'))
    rendering(patch)
    from train import apply as train_passes
    train_passes(patch)
    if not args.renderer_only:
        from runtime import apply as stability
        from interface import apply as settings
        stability(patch)
        settings(patch)
    tmp = args.output.with_suffix('.partial')
    tmp.write_text(patch.text,encoding="utf-8")
    tmp.replace(args.output)
    print(args.output, args.output.stat().st_size)

if __name__ == '__main__':
    main()
