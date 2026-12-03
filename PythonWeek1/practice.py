'''name="kathmandu"
print(len(name))
print(name.upper())
print("a" in name)
print("ha"*3)
'''
'''
# string
city="pokhara"
temp=24
print(f"{city}is{temp}")

#Conditionals
age=int(input("Enter your age : "))

if age < 18:
    print("teenager")
elif age < 17 :
    print("Child")
else :
    print("You are an adult")
    
#loops
for i in range (5):
    print("Hello")
    '''
    
#While loop : used when we want the loop to run as long as the conditions remain true,
#If the condition is false the loop stops

'''age =15
while age<18:
    print("u have 3 yrs to become an adult")
    age+=1
    '''
'''for ch in "abc":
    print(ch)
for i in range(10):
    print (i) 
    '''
'''
#Break & continue
for i in range(10):
    if i==5: 
        break
    if i % 2==0:
        continue
    print(i)
#Functions

def area(width,height=2):
    """Return area of rectangle"""
    return width*height
print(area(5,2))
print(area(5))
'''
'''
#Scope variable
def f():
    secret=70
    print(secret)
    return secret

f()

if "0":
    print("yes")
else:
    print("no")

def add(a,b):
   return(a+ b)

result= add(2,3)
print(result)
'''
'''
for i in range(1,101):
    if(i%3==0 and i%5==0):
        print("FizzBuzz")
    elif(i%5==0):
        print("Buzz")
    elif(i%3==0):
        print("FizzBuzz")
    else:
        print(i)
    '''
    #Comprehension
square=[i**2 for i in range(1,6)]
print(square)

d = {"a": 1, "b": 2}
print("1" in d, "a" in d)

print(len({1, 1, 2, 2, 3}))

t = (5)
print(type(t))

try:
    print(10 / 0)
except ZeroDivisionError:
    print("A")
finally:
    print("B")
    

    
    
        



