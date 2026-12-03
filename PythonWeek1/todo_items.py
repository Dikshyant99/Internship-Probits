class todo_items:
    def __init__(self,Title):
        if not Title.strip():
            raise ValueError("Title cant be empty")
        self.Title= Title
        self.done=False
        
    def mark_done(self):
        self.done=True
        
    def __str__(self):
        status="true" if self.done else ""
        return f"[{status}]{self.Title}"
    
if __name__=="__main__":
    item1=todo_items("Finish top_word")
    item2=todo_items("Learn type hint")
        
    item1.mark_done()
    
    print(item1)
    