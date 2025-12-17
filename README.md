# Karnaugh Map Minimization CLI Tool

A Python command-line tool for parsing boolean functions in sigma notation, generating truth tables, and producing minimized DNF/CNF expressions.

## Usage

### Direct Input
```bash
python main.py "sigma(0,1,2,5)"
python main.py "sigma(0,1,2) + sigma*(3,7)"  # with don't cares
```

### File Input
```bash
python main.py -f functions.txt
```

### Options
- `-f, --file FILE` — Input file with functions (one per line)
- `-o, --output FILE` — Output file for results
- `--no-color` — Disable colored output
- `--format {txt,csv}` — Output format for saved files
- `--show-kmap` — Display Karnaugh map visualization

## Examples

```bash
# Show truth table with colors
python main.py "sigma(0,1,4,5,6,7)"

# Save results to file
python main.py "sigma(0,1,2,5)" -o result.txt

# Process multiple functions from file
python main.py -f examples.txt --no-color
```

## Sigma Notation

- **Minterms**: `sigma(0,1,2,5)` — specifies which rows are 1
- **Don't cares**: `sigma*(3,7)` — specifies don't care terms
- **Combined**: `sigma(0,1,2) + sigma*(3)`
