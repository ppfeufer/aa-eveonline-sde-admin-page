"""
Initialize the tests
"""

# Standard Library
import secrets


def random_id(n: int = 26) -> int:
    """
    Generate a random ID

    :param n: Length of the ID
    :type n: int
    :return: A random ID
    :rtype: int
    """

    return secrets.randbits(n)
