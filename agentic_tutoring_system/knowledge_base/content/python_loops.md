# Python Loops

Loops are used in programming to repeat a specific block of code. Python has two primary loop types: `for` loops and `while` loops.

## The `for` Loop
A `for` loop is used for iterating over a sequence (that is either a list, a tuple, a dictionary, a set, or a string).

Example:
fruits = ["apple", "banana", "cherry"]
for fruit in fruits:
  print(fruit)

# Looping through a string
for char in "banana":
  print(char)

## The `range()` Function
The `range()` function returns a sequence of numbers, starting from 0 by default, and increments by 1 (by default), and stops before a specified number.
for x in range(6):  # Numbers 0 to 5
  print(x)

## The `while` Loop
With the `while` loop, we can execute a set of statements as long as a condition is true.

Example:
i = 1
while i < 6:
  print(i)
  if i == 3:
    break  # Exit the loop
  i += 1

## Loop Control Statements
- `break`: Stops the loop even if the while condition is true or the for loop has more items.
- `continue`: Skips the current iteration and continues with the next.
- `pass`: Used as a placeholder for future code.
