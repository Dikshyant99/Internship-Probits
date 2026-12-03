class BankAcc:
    def __init__(self,owner,balance=0):
        self.owner=owner
        self.balance=balance
    def deposite(self,amount):
       if amount <=0:
           raise ValueError("The numnber should be positive")
       self.balance+=amount
       
    def withdraw(self,amount):
        if amount>self.balance:
        
         raise ValueError("in sufficient funds")
        self.balance-=amount
    
acc=BankAcc("Dikshyant",5000)
acc.deposite(500)
print(acc.balance)

try:
    acc.withdraw(500)
except ValueError as e:
    print ( "error",e)
    

        
    
        
        
