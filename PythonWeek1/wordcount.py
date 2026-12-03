def word_frequency (text):
    count={}
    for word in text.lower().split():
     if word in count:
            count[word]+=1
     else:
            count[word]=1
    return count
if __name__=="_main_":
       print(word_frequency("the the the cat is madd"))
        