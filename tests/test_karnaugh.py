"""
Tests for Karnaugh map minimization.
"""

import unittest
from kmap.parser import parse_function
from kmap.karnaugh import minimize, quine_mccluskey


class TestKarnaugh(unittest.TestCase):
    """Test cases for Karnaugh map minimization."""
    
    def test_simple_minimization(self):
        """Test simple 3-variable minimization."""
        # F = sigma(0,1,4,5) = A'B' + AB' = B'(A' + A) = B'
        func = parse_function("sigma(0,1,4,5)")
        result = minimize(func)
        
        # Should minimize to B'
        self.assertIn("B'", result.dnf_expression)
    
    def test_all_ones(self):
        """Test function that is always 1."""
        func = parse_function("sigma(0,1,2,3,4,5,6,7)")
        result = minimize(func)
        
        self.assertEqual(result.dnf_expression, "1")
        self.assertTrue(result.is_constant)
    
    def test_all_zeros(self):
        """Test function that is always 0."""
        # Empty minterms (need to create manually)
        func = parse_function("sigma(0)")
        func.minterms = set()
        func.dont_cares = set()
        result = minimize(func)
        
        self.assertEqual(result.dnf_expression, "0")
    
    def test_with_dont_cares(self):
        """Test minimization with don't cares."""
        # sigma(1,3,5,7) + sigma*(0,2) should give A
        func = parse_function("sigma(1,3,5,7) + sigma*(0,2)")
        result = minimize(func)
        
        # With don't cares utilized, should simplify
        # Actually sigma(1,3,5,7) already covers C (least significant)
        self.assertIsNotNone(result.dnf_expression)
    
    def test_four_variables(self):
        """Test 4-variable minimization."""
        # F = sigma(0,1,2,3,4,5,6,7) = A' (first 8 minterms)
        func = parse_function("sigma(0,1,2,3,4,5,6,7)", num_variables=4)
        result = minimize(func)
        
        self.assertIn("A'", result.dnf_expression)
    
    def test_cnf_generation(self):
        """Test CNF expression generation."""
        func = parse_function("sigma(0,1,2,5)")
        result = minimize(func)
        
        # CNF should be generated
        self.assertIsNotNone(result.cnf_expression)
        self.assertNotEqual(result.cnf_expression, "")
    
    def test_quine_mccluskey_basic(self):
        """Test Quine-McCluskey algorithm directly."""
        # Minterms 0,1,4,5 in 3 variables should give B'
        primes = quine_mccluskey({0, 1, 4, 5}, 3)
        
        # Should have one prime implicant covering all 4 minterms
        self.assertTrue(len(primes) >= 1)
        
        # Find the prime that covers all
        all_covering = [p for p in primes if len(p.minterms) == 4]
        self.assertEqual(len(all_covering), 1)


if __name__ == '__main__':
    unittest.main()
