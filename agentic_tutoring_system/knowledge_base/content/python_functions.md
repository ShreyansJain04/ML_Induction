# Python Functions

A function is a block of organized, reusable code that is used to perform a single, related action. Functions provide better modularity for your application and a high degree of code reusing.

## Defining a Function
You define functions using the `def` keyword.

Example:
def greet(name):
  """This function greets the person passed in as a parameter."""
  print(f"Hello, {name}!")

## Calling a Function
To call a function, use the function name followed by parenthesis:
greet("World")  # Output: Hello, World!

## Parameters and Arguments
Information can be passed into functions as arguments. Arguments are specified after the function name, inside the parentheses. You can add as many arguments as you want, just separate them with a comma.

Example:
def add_numbers(x, y):
  return x + y

result = add_numbers(5, 3)
print(result)  # Output: 8

## Default Parameter Value
If you call the function without an argument, it uses the default value.

Example:
def my_country(country = "Norway"):
  print("I am from " + country)

my_country("Sweden")
my_country() # Uses default

## Return Values
To let a function return a value, use the `return` statement.
