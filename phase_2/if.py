# Here we understand the if statement
# it is used to make decision's
# for example if it rain's than take the umbrella

# syntax
# if condition: 
#    statement 1
#    statement 2
#    statement 3
# and soo on

# in python code must be indented by the same number odf spaces to show that it is inside the statement

# Example 1

age = int(input("Enter your age : "))
if age >= 18:
    print("You can vote")
    print("You can get a drivers licence")
print("This is after first if")


if age < 18:
    print("You cannot vote")
    print("You cannot get drivers license")
("This is after second if")

if age >= 60:
    print("You are a citizen")
print("This is after third if")    

if age <= 0:
    print("Now youre a big big liar")
print("This is after fourth if")

# Example 2

number = int(input("Enter a number : "))
if number > 0: 
    print("Youre number is a positive number")
print("This is after first if")

if number == 0:
    print("Youre number is 0")
print("This is after second if")

if number < 0:
    print("Youre number is a negitive number")
print("This is after third if")

# Example 3

password = str(input("Enter youre password : "))
if len(password) >= 8:
    print("Strong password")
print("This is after first if")

if len(password) <= 8:
    print("You have a weak password")
print("After second if")