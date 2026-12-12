# Q.1 
number = int(input("Enter a number : "))

if number > 0:
    print("Youre number is positive")

if number == 0:
    print("Youre number is 0")

if number < 0:
    print("Why is youre number in negative's")

# Q.2

marks = int(input("Enter youre marks : "))

if marks >= 50:
    print("Congrat's, you passed")

if marks < 50:
    print("You just failed")

# Q.3

temp = int(input("Give youre temprature in celcius : "))

if temp < 0:
    print("Freezing")

elif 0 <= temp <= 15:
    print("Cold")

elif 16 <= temp <= 25:
    print("Comfortable")

elif 26 <= temp <= 35:
    print("Warm")

else:
    print("HOTTTT!!!!")

# Q.4

age = int(input("What is youre age : "))
licence = input("Do you have a drivers license, yes or no : ")

if age >= 18:
    if license.lower() == "yes":
        print("You can drive.")
    if license.lower() == "no":
        print("You need a license to drive.")
else:
    print("You are too young to drive.")

# Q.5

day = int(input("Enter a number from 1-7 : "))

match day:
    case 1:
        print("Monday")
    case 2:
        print("Tuesday")
    case 3:
        print("Wednesday")
    case 4:
        print("Thursday")
    case 5:
        print("Friday")
    case 6:
        print("Saturday")
    case 7:
        print("Sunday")
    case _:
        print("invalid day")

# Q.6

num = int(input("Enter a number: "))

result = "Even" if num % 2 == 0 else "Odd"
print(result)

# Q.7

score = int(input("Enter your score: "))

attendance = int(input("Enter your attendance %: "))

if score >= 50:
    if attendance >= 75:
        print("Pass and eligible for certificate.")
    else:
        print("Pass but attendance is low.")
else:
    if attendance >= 75:
        print("Failed despite good attendance.")
    else:
        print("Failed and low attendance.")
status = "Merit" if score >= 85 else "Normal"
print(status)