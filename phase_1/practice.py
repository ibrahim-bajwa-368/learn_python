# Q.1
name = "Ibrahim"
age = 11
is_enrolled = True

print(f" A student's name is {name} his age is {age} and he is enrolled which is {is_enrolled}")

# Q.2
birth_year = int(input("Enter your birth year: "))
age = 2026 - birth_year
print("youre age is",age)

# Q.3
number_1 = int(input("Enter a number from 0-20: "))
number_2 = int(input("Enter another number: "))
sum = number_1 + number_2
print("The sum of the numbers were",sum)
difference = number_1 - number_2
print("The difference of the numbers were",difference)
product = number_1 * number_2
print ("And the product of them is",product)
greater_than = number_1 > number_2
print(f"And {number_1} greater {number_2} is {greater_than}")

# Q.4
text = "python programming"
print(text[0:6])
extracted = text[0:6]
print(extracted.upper())
print("pro" in text)

# Q.5

score = 50
score += 20
print("Final score:", score)
print("Is score between 60 and 100?", (score > 60) and (score < 100))