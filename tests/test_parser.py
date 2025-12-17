"""
Tests for the sigma notation parser.
"""

import unittest
from kmap.parser import parse_function, ParsedFunction, ParserError


class TestParser(unittest.TestCase):
    """Test cases for the parser module."""
    
    def test_basic_sigma(self):
        """Test basic sigma notation parsing."""
        func = parse_function("sigma(0,1,2,5)")
        self.assertEqual(func.minterms, {0, 1, 2, 5})
        self.assertEqual(func.dont_cares, set())
        self.assertEqual(func.num_variables, 3)
    
    def test_sigma_with_spaces(self):
        """Test sigma with spaces."""
        func = parse_function("sigma( 0, 1, 2, 5 )")
        self.assertEqual(func.minterms, {0, 1, 2, 5})
    
    def test_sigma_unicode(self):
        """Test Unicode sigma symbol."""
        func = parse_function("Σ(0,1,2,5)")
        self.assertEqual(func.minterms, {0, 1, 2, 5})
    
    def test_sigma_with_dont_cares(self):
        """Test sigma with don't care terms."""
        func = parse_function("sigma(0,1,2) + sigma*(3,7)")
        self.assertEqual(func.minterms, {0, 1, 2})
        self.assertEqual(func.dont_cares, {3, 7})
    
    def test_four_variables(self):
        """Test 4-variable function."""
        func = parse_function("sigma(0,1,2,5,8,10,15)")
        self.assertEqual(func.num_variables, 4)
    
    def test_range_notation(self):
        """Test range notation."""
        func = parse_function("sigma(0-3,5)")
        self.assertEqual(func.minterms, {0, 1, 2, 3, 5})
    
    def test_invalid_empty(self):
        """Test empty input error."""
        with self.assertRaises(ParserError):
            parse_function("")
    
    def test_invalid_syntax(self):
        """Test invalid syntax error."""
        with self.assertRaises(ParserError):
            parse_function("invalid")
    
    def test_term_too_large(self):
        """Test term exceeding maximum."""
        with self.assertRaises(ParserError):
            parse_function("sigma(0,1,16)")
    
    def test_conflicting_terms(self):
        """Test conflicting minterms and don't cares."""
        with self.assertRaises(ValueError):
            parse_function("sigma(0,1,2) + sigma*(1,3)")
    
    def test_negative_term(self):
        """Test negative term error."""
        with self.assertRaises(ParserError):
            parse_function("sigma(-1,0,1)")
    
    def test_forced_three_variables(self):
        """Test forcing 3 variables."""
        func = parse_function("sigma(0,1,2)", num_variables=3)
        self.assertEqual(func.num_variables, 3)
    
    def test_forced_four_variables(self):
        """Test forcing 4 variables."""
        func = parse_function("sigma(0,1,2)", num_variables=4)
        self.assertEqual(func.num_variables, 4)


if __name__ == '__main__':
    unittest.main()
