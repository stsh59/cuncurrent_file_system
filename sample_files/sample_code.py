"""
Sample Python Script for Testing File Sharing
==============================================

This is a sample Python file that can be used to test
uploading and downloading code files through the system.
"""


def greet(name):
    """
    A simple greeting function.
    
    Args:
        name: Name of the person to greet
        
    Returns:
        str: Greeting message
    """
    return f"Hello, {name}! Welcome to the File Sharing System!"


def calculate_sum(numbers):
    """
    Calculate the sum of a list of numbers.
    
    Args:
        numbers: List of numbers
        
    Returns:
        int/float: Sum of all numbers
    """
    total = 0
    for num in numbers:
        total += num
    return total


def main():
    """
    Main function demonstrating the sample code.
    """
    print("=== File Sharing System - Sample Code ===")
    print()
    
    print(greet("User"))
    print()
    
    test_numbers = [1, 2, 3, 4, 5]
    result = calculate_sum(test_numbers)
    print(f"Sum of {test_numbers} = {result}")
    print()
    
    print("This file was successfully transferred!")
    print("The file sharing system works correctly!")


if __name__ == "__main__":
    main()

