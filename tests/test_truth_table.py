"""
Tests for truth table generation.
"""

import unittest
from kmap.parser import parse_function
from kmap.truth_table import generate_truth_table, TruthTable


class TestTruthTable(unittest.TestCase):
    """Test cases for truth table generation."""
    
    def test_basic_table_3vars(self):
        """Test 3-variable truth table generation."""
        func = parse_function("sigma(0,1,2,5)")
        table = generate_truth_table(func)
        
        self.assertEqual(table.num_variables, 3)
        self.assertEqual(table.num_rows, 8)
        self.assertEqual(table.variable_names, ['A', 'B', 'C'])
    
    def test_table_outputs(self):
        """Test correct outputs in truth table."""
        func = parse_function("sigma(0,5,7)")
        table = generate_truth_table(func)
        
        # Check specific outputs
        # Row 0 (000) should be 1
        self.assertEqual(table.rows[0][1], 1)
        # Row 5 (101) should be 1
        self.assertEqual(table.rows[5][1], 1)
        # Row 7 (111) should be 1
        self.assertEqual(table.rows[7][1], 1)
        # Row 3 (011) should be 0
        self.assertEqual(table.rows[3][1], 0)
    
    def test_table_with_dont_cares(self):
        """Test truth table with don't cares."""
        func = parse_function("sigma(0,1) + sigma*(2,3)")
        table = generate_truth_table(func)
        
        # Row 0 should be 1
        self.assertEqual(table.rows[0][1], 1)
        # Row 2 should be None (don't care)
        self.assertIsNone(table.rows[2][1])
        # Row 4 should be 0
        self.assertEqual(table.rows[4][1], 0)
    
    def test_custom_variable_names(self):
        """Test custom variable names."""
        func = parse_function("sigma(0,1,2)")
        table = generate_truth_table(func, variable_names=['X', 'Y', 'Z'])
        
        self.assertEqual(table.variable_names, ['X', 'Y', 'Z'])
    
    def test_table_4vars(self):
        """Test 4-variable truth table."""
        func = parse_function("sigma(0,1,2,5,8,10,15)")
        table = generate_truth_table(func)
        
        self.assertEqual(table.num_variables, 4)
        self.assertEqual(table.num_rows, 16)


if __name__ == '__main__':
    unittest.main()
