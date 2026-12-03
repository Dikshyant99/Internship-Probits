# Convertiong celsius to fahrenheit
def c_to_f(c):
    f=c*9/5+32
    return f
print(c_to_f(100))

#Converting fahrenheit to celsius
def f_to_c(f):
    formula=(f-32)*5/9
    return formula
print(f_to_c(100))

#Vowels
def count_vowel(text):
    count =0
    for ch in text:
        if ch.lower() in "a,e,i,o,u":
            count+=1
    return count

print(count_vowel("KATHMANDU"))

