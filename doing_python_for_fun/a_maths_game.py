maths = str(input("Hey are you bound to do some maths, yes or no : "))
if maths.lower() == "yes":
    num1 = float(input("Great, well enter a number : "))
    num2 = float(input("Now enter another number : "))
    operation = (input("Now tell, should I multiply, divide, add or subtract : "))
    if operation.lower() == "multiply":
        multiply = float(input("What so you think the answer? : "))
        if multiply == num1 * num2:
            print("Correct")
        else:
            print("No it was", num1 * num2)
    elif operation.lower() == "divide":
        divide = float(input("What do you think was the answer? : "))
        if divide == num1 / num2:
            print("Correct")
        else:
            print("No it was", num1 / num2)
    elif operation.lower() == "add":
        add = float(input("What do you think is the awnser? : "))
        if add == num1 + num2:
            print("Correct")
        else:
            print("No it was", num1 + num2)
    elif operation.lower() == "subtract":
        subtract = float(input("What do you think the answer is? : "))
        if subtract == num1 - num2:
            print("Correct")
        else:
            print("No it was", num1 - num2)
    else:
        print("I said add, subtract or multiply")
else:
    print("Ok well come back later when you wanna do some math's")