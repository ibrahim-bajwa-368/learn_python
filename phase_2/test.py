# Q.1

age = int(input("Enter youre age : "))

if age > 0 and age < 13:
    print("child")

if age >= 13 and age <= 17:
    print("Teenager")

if age >= 18:
    print("Adult")

# Q.2

account_balance = float(input("Enter your balance: "))
withdraw_balance = float(input("How much you want to withdraw: "))

if account_balance > 0:
    if withdraw_balance <= account_balance:
        print("Withdrawl succsesful")
        print("remaining balance is",account_balance - withdraw_balance)
    else:
        print("Infucciant balance")
else:
    print("invalid balance")

