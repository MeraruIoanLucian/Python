import re
import csv
from typing import List, Optional


class Colors:
    def __init__(self, enabled: bool = True):
        self.enabled = enabled

    @property
    def RED(self): return '\033[91m' if self.enabled else ''
    @property
    def GREEN(self): return '\033[92m' if self.enabled else ''
    @property
    def YELLOW(self): return '\033[93m' if self.enabled else ''
    @property
    def BLUE(self): return '\033[94m' if self.enabled else ''
    @property
    def MAGENTA(self): return '\033[95m' if self.enabled else ''
    @property
    def CYAN(self): return '\033[96m' if self.enabled else ''
    @property
    def BOLD(self): return '\033[1m' if self.enabled else ''
    @property
    def RESET(self): return '\033[0m' if self.enabled else ''

    def colorize_bit(self, bit: int) -> str:
        if bit == 1:
            return f"{self.GREEN}1{self.RESET}"
        elif bit == 0:
            return f"{self.RED}0{self.RESET}"
        else:
            return f"{self.YELLOW}X{self.RESET}"


def strip_ansi(text: str) -> str:
    return re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])').sub('', text)


def format_table(headers: List[str], rows: List[List[str]], colors: Optional[Colors] = None) -> str:
    if not rows:
        return ""

    col_widths = [len(h) for h in headers]
    for row in rows:
        for i, cell in enumerate(row):
            col_widths[i] = max(col_widths[i], len(strip_ansi(cell)))

    lines = []
    header_line = (colors.BOLD if colors else "") + " │ ".join(h.center(col_widths[i]) for i, h in enumerate(headers))
    if colors:
        header_line += colors.RESET
    lines.append(header_line)
    lines.append("─┼─".join("─" * w for w in col_widths))

    for row in rows:
        row_parts = [cell + " " * (col_widths[i] - len(strip_ansi(cell))) for i, cell in enumerate(row)]
        lines.append(" │ ".join(row_parts))

    return "\n".join(lines)


def save_to_file(content: str, filepath: str, format_type: str = 'txt') -> None:
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(strip_ansi(content))


def save_table_csv(headers: List[str], rows: List[List[str]], filepath: str) -> None:
    with open(filepath, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows([[strip_ansi(cell) for cell in row] for row in rows])


def print_error(message: str, colors: Optional[Colors] = None) -> None:
    import sys
    if colors:
        print(f"{colors.RED}Error: {message}{colors.RESET}", file=sys.stderr)
    else:
        print(f"Error: {message}", file=sys.stderr)


def print_success(message: str, colors: Optional[Colors] = None) -> None:
    if colors:
        print(f"{colors.GREEN}{message}{colors.RESET}")
    else:
        print(message)
