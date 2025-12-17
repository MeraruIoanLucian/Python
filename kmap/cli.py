import argparse
import sys
import re
from typing import List, Optional
from .parser import parse_function, parse_file, ParsedFunction, ParserError
from .truth_table import generate_truth_table, format_truth_table
from .karnaugh import minimize, format_kmap
from .utils import Colors, print_error, print_success, save_to_file


def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='kmap',
        description='Karnaugh Map Minimization Tool',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  %(prog)s "sigma(0,1,2,5)"              Basic minterm expression
  %(prog)s "sigma(0,1,2) + sigma*(3)"    With don't care terms
  %(prog)s -f functions.txt              Read from file
  %(prog)s "sigma(0,1,4,5)" -o out.txt   Save results to file
'''
    )
    parser.add_argument('expressions', nargs='*', metavar='expression', help='Boolean function(s) in sigma notation')
    parser.add_argument('-f', '--file', metavar='FILE', help='Input file with functions')
    parser.add_argument('-o', '--output', metavar='FILE', help='Output file for results')
    parser.add_argument('-n', '--num-vars', type=int, choices=[3, 4], help='Force number of variables')
    parser.add_argument('--no-color', action='store_true', help='Disable colored output')
    parser.add_argument('--format', choices=['txt', 'csv'], default='txt', help='Output format')
    parser.add_argument('--show-kmap', action='store_true', help='Display Karnaugh map')
    parser.add_argument('--show-table', action='store_true', help='Display truth table')
    parser.add_argument('-v', '--verbose', action='store_true', help='Show detailed output')
    return parser


def process_function(func: ParsedFunction, colors: Colors, show_table=False, show_kmap=False, verbose=False) -> str:
    lines = []
    lines.append(f"\n{colors.BOLD}{colors.CYAN}{'═' * 60}{colors.RESET}")
    lines.append(f"{colors.BOLD}Function: {func.original_input}{colors.RESET}")
    lines.append(f"{colors.CYAN}{'═' * 60}{colors.RESET}")

    var_names = list("ABCD"[:func.num_variables])
    lines.append(f"\n{colors.BOLD}Variables:{colors.RESET} {', '.join(var_names)} ({func.num_variables} variables)")
    lines.append(f"{colors.BOLD}Minterms:{colors.RESET} {sorted(func.minterms)}")
    if func.dont_cares:
        lines.append(f"{colors.BOLD}Don't cares:{colors.RESET} {sorted(func.dont_cares)}")

    if show_table or verbose:
        lines.append(f"\n{colors.BOLD}{colors.YELLOW}─── Truth Table ───{colors.RESET}\n")
        lines.append(format_truth_table(generate_truth_table(func, var_names), colors))

    if show_kmap or verbose:
        lines.append(f"\n{colors.BOLD}{colors.YELLOW}─── Karnaugh Map ───{colors.RESET}\n")
        lines.append(format_kmap(func, colors))

    result = minimize(func, var_names)
    lines.append(f"\n{colors.BOLD}{colors.YELLOW}─── Minimized Expressions ───{colors.RESET}\n")

    def highlight(expr):
        for var in "ABCD":
            expr = expr.replace(f"{var}'", f"{colors.MAGENTA}{var}'{colors.RESET}")
            expr = re.sub(rf'\b{var}\b(?!\')', f"{colors.CYAN}{var}{colors.RESET}", expr)
        return expr

    lines.append(f"{colors.BOLD}DNF (FND):{colors.RESET}")
    if result.is_constant is True:
        lines.append(f"  F = {colors.GREEN}1{colors.RESET}")
    elif result.is_constant is False:
        lines.append(f"  F = {colors.RED}0{colors.RESET}")
    else:
        lines.append(f"  F = {highlight(result.dnf_expression)}")

    lines.append(f"\n{colors.BOLD}CNF (FNC):{colors.RESET}")
    if result.is_constant is True:
        lines.append(f"  F = {colors.GREEN}1{colors.RESET}")
    elif result.is_constant is False:
        lines.append(f"  F = {colors.RED}0{colors.RESET}")
    else:
        lines.append(f"  F = {highlight(result.cnf_expression)}")

    if verbose and result.essential_implicants:
        lines.append(f"\n{colors.BOLD}Prime Implicants:{colors.RESET} {len(result.prime_implicants)}")
        lines.append(f"{colors.BOLD}Essential Implicants:{colors.RESET} {len(result.essential_implicants)}")
        for imp in result.essential_implicants:
            lines.append(f"  • {imp.to_term_dnf(var_names)} (covers: {sorted(imp.minterms & func.minterms)})")

    return "\n".join(lines)


def main(argv: Optional[List[str]] = None) -> int:
    parser = create_parser()
    args = parser.parse_args(argv)
    colors = Colors(enabled=not args.no_color)
    functions: List[ParsedFunction] = []

    for expr in args.expressions:
        try:
            functions.append(parse_function(expr, args.num_vars))
        except ParserError as e:
            print_error(str(e), colors)
            return 1

    if args.file:
        try:
            functions.extend(parse_file(args.file, args.num_vars))
        except FileNotFoundError:
            print_error(f"File not found: {args.file}", colors)
            return 1
        except ParserError as e:
            print_error(str(e), colors)
            return 1

    if not functions:
        parser.print_help()
        return 0

    output_parts = []
    for func in functions:
        try:
            output = process_function(func, colors, args.show_table, args.show_kmap, args.verbose)
            output_parts.append(output)
            print(output)
        except Exception as e:
            print_error(f"Processing error: {e}", colors)
            return 1

    if args.output:
        try:
            save_to_file("\n".join(output_parts), args.output, args.format)
            print_success(f"\nResults saved to: {args.output}", colors)
        except IOError as e:
            print_error(f"Could not save file: {e}", colors)
            return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
