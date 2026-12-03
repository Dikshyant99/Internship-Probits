def FizzBuzz(n:int)->None:
 for i in range(1,n+1):
    if(i%3==0 and i%5==0):
        print("FizzBuzz")
    elif(i%5==0):
        print("Buzz")
    elif(i%3==0):
        print("FizzBuzz")
    else:
        print(i)
        
if __name__=="__main__":
    FizzBuzz(100)
    