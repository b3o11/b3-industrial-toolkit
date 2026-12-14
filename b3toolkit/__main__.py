import argparse
import json
from . import kpi, analytics, __version__
from .scanner import scan, report
from .batch import reconcile_csv

def main():
    p = argparse.ArgumentParser(description='B3 Industrial Toolkit')
    p.add_argument('--version', action='version', version=__version__)
    sub = p.add_subparsers(dest='command', required=True)
    for name, fields in [('yield', ['output', 'input_mass']), ('rejection', ['rejected', 'total']), ('productivity', ['output', 'hours']), ('oee', ['planned_minutes', 'run_minutes', 'ideal_cycle_minutes', 'total', 'good'])]:
        cmd = sub.add_parser(name)
        for field in fields:
            cmd.add_argument(field, type=float)
    cmd = sub.add_parser('reconcile')
    for field in ('opening', 'receipts', 'issues', 'counted'):
        cmd.add_argument(field)
    cmd = sub.add_parser('downtime')
    for field in ('planned', 'stopped'):
        cmd.add_argument(field, type=float)
    cmd = sub.add_parser('scan')
    cmd.add_argument('workbook')
    cmd.add_argument('report')
    cmd = sub.add_parser('reconcile-csv')
    cmd.add_argument('source')
    cmd.add_argument('destination')
    args = p.parse_args()
    values = vars(args).copy()
    command = values.pop('command')
    try:
        if command == 'scan':
            rows = scan(args.workbook)
            report(rows, args.report)
            result = {'stored_errors': len(rows)}
        elif command == 'reconcile-csv':
            result = reconcile_csv(**values)
        elif command == 'reconcile':
            result = analytics.reconcile(**values)
        elif command == 'downtime':
            result = analytics.downtime(**values)
        else:
            fn = {'yield': kpi.material_yield, 'rejection': kpi.rejection_rate, 'productivity': kpi.productivity, 'oee': kpi.oee}[command]
            result = {'value': fn(**values)}
        print(json.dumps(result, allow_nan=False))
    except (ValueError, OSError) as e:
        p.exit(2, f'Error: {e}\n')

if __name__ == '__main__':
    main()
