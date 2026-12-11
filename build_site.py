import argparse
from hashlib import sha256
import json
from pathlib import Path


def build(source, target):
    data = json.loads(source.read_text(encoding='utf-8'))
    months = data['months']
    if not months or any('sums' not in month or 'details' not in month for month in months.values()):
        raise ValueError('需要至少一个包含 sums 和 details 的月份')
    canonical = json.dumps(months, ensure_ascii=False, sort_keys=True)
    version = sha256(canonical.encode('utf-8')).hexdigest()[:10]
    payload = json.dumps({'schema': 1, 'version': version, 'months': months}, ensure_ascii=False)
    for character, escaped in (('&', r'\u0026'), ('<', r'\u003c'), ('>', r'\u003e')):
        payload = payload.replace(character, escaped)
    template = (Path(__file__).parent / 'web/site.template.html').read_text(encoding='utf-8')
    if template.count('__LEDGER_DATA__') != 1:
        raise ValueError('模板需要包含一个账本数据占位符')
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(template.replace('__LEDGER_DATA__', payload), encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('source', type=Path)
    parser.add_argument('target', type=Path)
    arguments = parser.parse_args()
    build(arguments.source, arguments.target)
