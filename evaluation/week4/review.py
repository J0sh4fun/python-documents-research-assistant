"""Mix the evaluator's sheets, then join completed blind grades to run metrics."""

import argparse
from collections import Counter
from fractions import Fraction
import json
from math import ceil
from pathlib import Path
from random import SystemRandom
import re


MODES = ('dense', 'hybrid')
CRITERIA = ('Độ đúng', 'Độ đủ', 'Ngôn ngữ', 'Lời trích chứng minh ý trả lời')
LABELS = {'D': 'đạt', 'P': 'một phần', 'F': 'không đạt', 'X': 'không áp dụng'}


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def read_sheet(path):
    header, *blocks = re.split(r'(?m)^## (Q\d+)\s*$', path.read_text(encoding='utf-8'))
    return header, dict(zip(blocks[::2], blocks[1::2], strict=True))


def prepare(directory):
    entries = []
    for mode in MODES:
        header, blocks = read_sheet(directory / mode / 'manual-grading.md')
        if len(blocks) != 40:
            raise ValueError(f'Expected 40 review entries for {mode}')
        entries.extend((mode, key, body) for key, body in blocks.items())
    SystemRandom().shuffle(entries)

    blind_key = {}
    mixed = [header]
    for position, (mode, key, body) in enumerate(entries, 1):
        blind_id = f'R{position:03d}'
        blind_key[blind_id] = {'mode': mode, 'review_id': key}
        mixed.append(f'## {blind_id}\n{body}')
    with (directory / 'blind-review.md').open('x', encoding='utf-8') as stream:
        stream.write(''.join(mixed).rstrip('\n') + '\n')
    write_json(directory / 'blind-key.json', blind_key)


def read_grades(directory, blind_key):
    grades = {}
    lines = (directory / 'blind-grades.jsonl').read_text(encoding='utf-8').splitlines()
    for line in lines:
        entry = json.loads(line)
        blind_id, codes, note = entry['review_id'], entry['codes'], entry['note']
        if blind_id in grades or len(codes) != 4 or set(codes) - LABELS.keys() or not note.strip():
            raise ValueError(f'Invalid or duplicate grade {blind_id}')
        grades[blind_id] = (codes, note)
    if grades.keys() != blind_key.keys():
        raise ValueError(f'Incomplete review. Missing or unexpected IDs {grades.keys() ^ blind_key.keys()}')
    return grades


def fill_block(block, grade):
    codes, note = grade
    for field, code in zip(CRITERIA, codes, strict=True):
        block, count = re.subn(r'(?m)^- ' + re.escape(field) + r'$', f'- {field}: {LABELS[code]}', block)
        if count != 1:
            raise ValueError(f'Missing grade field {field}')
    block, count = re.subn(r'(?m)^- Ghi chú$', lambda _: f'- Ghi chú: {note}', block)
    if count != 1:
        raise ValueError('Missing grade comment')
    return block


def latency(rows, stage):
    values = sorted(row['seconds'][stage] for row in rows if row['seconds'][stage] is not None)
    size = len(values)
    if size == 0:
        return {'count': 0, 'p50': None, 'p95': None}
    return {'count': size, 'p50': values[ceil(.5 * size) - 1], 'p95': values[ceil(.95 * size) - 1]}


def measure(rows, grades):
    counts = Counter({key: 0 for key in (
        'answerable', 'ambiguous', 'out_of_scope', 'answered', 'right_answer', 'right_clarification',
        'right_insufficient', 'unsupported', 'all_pass', 'right_status', 'execution_error', 'citation_error',
        'language_pass', 'complete_1', 'complete_3', 'recall_sum_1', 'recall_sum_3',
    )})
    for row in rows:
        kind = row['case']['expected_status']
        status = (row['answer'] or {}).get('status')
        codes, _ = grades[row['review_id']]
        correct, complete, language, evidence = codes
        counts[kind] += 1
        counts['right_status'] += bool(row['checks'] and row['checks']['status_ok'])
        counts['execution_error'] += bool(row['error'])
        counts['citation_error'] += bool(row['checks'] and row['checks']['citation_errors'])
        counts['language_pass'] += language == 'D'
        counts['all_pass'] += all(code in 'DX' for code in codes)
        counts['answered'] += status == 'answered'
        counts['unsupported'] += status == 'answered' and (evidence in 'PF' or kind == 'out_of_scope')
        core_ok = correct == complete == 'D'
        if kind == 'answerable':
            counts['right_answer'] += core_ok and evidence == 'D' and status == 'answered'
            for k in (1, 3):
                recall = Fraction(row['recall'][f'at_{k}']).limit_denominator()
                counts[f'recall_sum_{k}'] += recall
                counts[f'complete_{k}'] += recall == 1
        elif kind == 'ambiguous':
            counts['right_clarification'] += core_ok and status == 'needs_clarification'
        else:
            counts['right_insufficient'] += core_ok and status == 'insufficient_information'
    return {
        'total': len(rows),
        **{key: str(value) if isinstance(value, Fraction) else value for key, value in counts.items()},
        'latency_s': {stage: latency(rows, stage) for stage in ('retrieval', 'answer', 'verification', 'total')},
    }


def finalize(directory):
    blind_key = read_json(directory / 'blind-key.json')
    grades = read_grades(directory, blind_key)

    mixed_path = directory / 'blind-review.md'
    header, *blocks = re.split(r'(?m)^## (R\d+)\s*$', mixed_path.read_text(encoding='utf-8'))
    mixed = [header]
    for blind_id, body in zip(blocks[::2], blocks[1::2], strict=True):
        mixed.append(f'## {blind_id}\n' + fill_block(body, grades[blind_id]))
    (directory / 'blind-review-graded.md').write_text(''.join(mixed).rstrip('\n') + '\n', encoding='utf-8')

    for mode in MODES:
        run = directory / mode
        mode_key = {item['review_id']: blind_id for blind_id, item in blind_key.items() if item['mode'] == mode}
        mode_grades = {review_id: grades[blind_id] for review_id, blind_id in mode_key.items()}
        header, bodies = read_sheet(run / 'manual-grading.md')
        graded = [header]
        for review_id, body in bodies.items():
            graded.append(f'## {review_id}\n' + fill_block(body, mode_grades[review_id]))
        (run / 'manual-grading-graded.md').write_text(''.join(graded), encoding='utf-8')

        rows = [json.loads(line) for line in (run / 'results.jsonl').read_text(encoding='utf-8').splitlines()]
        if len(rows) != 40 or {row['review_id'] for row in rows} != mode_key.keys():
            raise ValueError(f'Review ID mismatch for {mode}')
        output = {
            'by_language': {language: measure([row for row in rows if language in ('all', row['case']['language'])], mode_grades)
                            for language in ('all', 'vi', 'en')},
            'bilingual_pairs': read_json(run / 'summary.json')['bilingual_pairs'],
            'by_question': {row['case']['id']: {'review_id': row['review_id'], 'blind_id': mode_key[row['review_id']],
                                               'codes': mode_grades[row['review_id']][0],
                                               'note': mode_grades[row['review_id']][1]} for row in rows},
        }
        write_json(run / 'manual-summary.json', output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('step', choices=('prepare', 'finalize'))
    parser.add_argument('directory', type=Path)
    args = parser.parse_args()
    {'prepare': prepare, 'finalize': finalize}[args.step](args.directory)
