import re
from dataclasses import dataclass
from typing import List, Set, Optional


@dataclass
class ParsedFunction:
    minterms: Set[int]
    dont_cares: Set[int]
    num_variables: int
    original_input: str

    def __post_init__(self):
        overlap = self.minterms & self.dont_cares
        if overlap:
            raise ValueError(f"Conflicting terms: {sorted(overlap)} appear in both minterms and don't cares")

    @property
    def max_minterm(self) -> int:
        return (2 ** self.num_variables) - 1

    @property
    def all_terms(self) -> Set[int]:
        return self.minterms | self.dont_cares


class ParserError(Exception):
    def __init__(self, message: str, position: Optional[int] = None, input_string: Optional[str] = None):
        self.message = message
        self.position = position
        self.input_string = input_string
        super().__init__(self._format_message())

    def _format_message(self) -> str:
        if self.position is not None and self.input_string is not None:
            return f"{self.message}\n  {self.input_string}\n  {' ' * self.position}^"
        return self.message


def parse_function(input_string: str, num_variables: Optional[int] = None) -> ParsedFunction:
    original = input_string
    input_string = input_string.strip()

    if not input_string:
        raise ParserError("Empty input string")

    input_string = input_string.replace('Σ', 'sigma').replace('σ', 'sigma')
    sigma_pattern = r'sigma\*?\s*\(\s*([^)]*)\s*\)'
    minterms: Set[int] = set()
    dont_cares: Set[int] = set()

    matches = list(re.finditer(sigma_pattern, input_string, re.IGNORECASE))
    if not matches:
        raise ParserError("Invalid syntax. Expected sigma notation like 'sigma(0,1,2,5)' or 'Σ(0,1,2,5)'", input_string=original)

    for match in matches:
        full_match = match.group(0)
        numbers_str = match.group(1).strip()
        start = match.start()
        is_dont_care = start + 5 < len(input_string) and input_string[start:start+6].lower() == 'sigma*'

        if not numbers_str:
            term_type = "don't care" if is_dont_care else "minterm"
            raise ParserError(f"Empty {term_type} list", position=match.start(), input_string=original)

        terms = parse_number_list(numbers_str, match.start(), original)
        if is_dont_care:
            dont_cares.update(terms)
        else:
            minterms.update(terms)

    remaining = input_string
    for match in matches:
        remaining = remaining[:match.start()] + ' ' * len(match.group(0)) + remaining[match.end():]
    remaining = re.sub(r'[\s+]+', '', remaining)
    if remaining:
        raise ParserError(f"Unexpected content: '{remaining}'", input_string=original)

    all_terms = minterms | dont_cares
    if not all_terms:
        raise ParserError("No terms specified", input_string=original)

    max_term = max(all_terms)
    if num_variables is None:
        if max_term <= 7:
            num_variables = 3
        elif max_term <= 15:
            num_variables = 4
        else:
            raise ParserError(f"Term {max_term} is too large. Maximum is 15 for 4 variables.", input_string=original)

    if num_variables < 3 or num_variables > 4:
        raise ParserError(f"Number of variables must be 3 or 4, got {num_variables}", input_string=original)

    max_allowed = (2 ** num_variables) - 1
    for term in all_terms:
        if term < 0:
            raise ParserError(f"Negative term {term} is not allowed", input_string=original)
        if term > max_allowed:
            raise ParserError(f"Term {term} exceeds maximum {max_allowed} for {num_variables} variables", input_string=original)

    return ParsedFunction(minterms=minterms, dont_cares=dont_cares, num_variables=num_variables, original_input=original)


def parse_number_list(numbers_str: str, base_pos: int, original_input: str) -> Set[int]:
    terms: Set[int] = set()
    parts = numbers_str.split(',')

    for i, part in enumerate(parts):
        part = part.strip()
        if not part:
            if i == len(parts) - 1 and len(parts) > 1:
                continue
            raise ParserError("Empty term in list", position=base_pos, input_string=original_input)

        if '-' in part and not part.startswith('-'):
            range_match = re.match(r'(\d+)\s*-\s*(\d+)', part)
            if range_match:
                start, end = int(range_match.group(1)), int(range_match.group(2))
                if start > end:
                    raise ParserError(f"Invalid range {start}-{end}: start must be <= end", input_string=original_input)
                terms.update(range(start, end + 1))
                continue

        try:
            terms.add(int(part))
        except ValueError:
            raise ParserError(f"Invalid number: '{part}'", position=base_pos, input_string=original_input)

    return terms


def parse_file(filepath: str, num_variables: Optional[int] = None) -> List[ParsedFunction]:
    functions = []
    with open(filepath, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            try:
                functions.append(parse_function(line, num_variables))
            except ParserError as e:
                raise ParserError(f"Line {line_num}: {e.message}", input_string=line)

    if not functions:
        raise ParserError("No valid functions found in file")
    return functions
