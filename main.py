print("=====================")
print("    АНКЕТА ПОЛЬЗОВАТЕЛЯ")
print("=====================")
name = input("Как тебя зовут?")
age = int(input("Какой у тебя возраст?"))
city = input("Введите свой город?")
print("\n=== ТВОЯ АНКЕТА ===")
print("Имя: ", name)
print("Возраст: ", age)
print("Город: ", city)
if age >= 18:
    print("Совершеннолетний")
else:
    print("Несовершеннолетний")
print("Через 5 лет тебе будет: ", age + 5)
def show_greeting(name):
    result = "Привет, " + name
    return result
answer = show_greeting(name)
print(answer)


print("=====================")
print("         АНКЕТА ЗАВЕРШЕНА")
print("=====================")




