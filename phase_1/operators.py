# here we learn python operators

"""
we learn different type of operators
1. Arthemtic operators
2. Reletational operators
3. Assignment operatots
4. Logical operators
5. Membership operators
6. Indentify operators
"""


# Arethmetic operators

a = 5
b = 10
print(a+b)
ans = a + b
print("Answer of a + b is :", ans)
print(a - b)  
ans = a - b
print("Answer of a - b is :", ans)
print(a * b)   
ans = a * b
print("Answer of a * b is :", ans)
print(a / b)  
ans = a / b
print("Answer of a / b is :", ans)
print(b/a)
ans = b / a
print("Answer of b / a is :", ans)
print(a % b)   
ans = a % b
print("Answer of a % b is :", ans)
print(a ** b) 
ans = a ** b
print("Answer of a ** b is :", ans)
print(a // b)  
ans = a // b
print("Answer of a // b is :", ans)
# exit()


# relational operators

print(a > b)   
ibrahim = a > b
print("The output of a > b is",ibrahim)
bajwa = type(ibrahim)
print(bajwa)
print(a < b)  
print(a == b)  
print(a != b)  
print(a >= b)  
print(a <= b) 

# assignment operators

a = b  
print(a)

a += b  
print(a)

a -= b  
print(a)

a *= b  
print(a)

a /= b  
print(a)

a %= b  
print(a)

a **= b 
print(a)

a //= b 
print(a)
exit()

# logical operators
c = True
d = False
a = 10
b = 5
print(c and d)   # and -> if both are true then true
print(c or d)    # or -> if either is true then true
print(not c)     # not -> reverse the value

# print(c ^ d)     # xor -> if either is true then true
print("And operator :", (a > b) and (b < a))
print("Or operator :", (a < b) or (b > a))
print("Not operator :", not (a > b))
# exit()

# membership operators
name = "ibrahim bajwa"
print("a" in name)   
print("b" not in name)   
print("adan" in name)   
print("baj" not in name)  
print("ibrahim" in name * 2)   
print("ibrahim" not in name * 2)   


# identity operators

a = 10
b = 10
name = 'ibrahim'
print(a is b)   
print(a is not b)   
print(name is "ibrahim")
print(name is not "ibrahim")