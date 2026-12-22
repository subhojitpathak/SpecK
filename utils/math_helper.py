"""Team Standard: Math helper utilities.

This module provides small math helper functions used across the repository.

The add function intentionally relies on Python's + operator semantics and will
raise TypeError for unsupported operand types (e.g. int + str). No type
enforcement is performed.
"""


def add(a, b):
    """Return a + b using Python's + semantics.

    Parameters
    - a, b: operands that support the + operator.

    Returns
    - The result of a + b.
    """
    return a + b
