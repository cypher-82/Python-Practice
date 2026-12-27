import random

def numbers_game():

    answer = random.randint(0, 100)

    while True:

        guess_number = int(input('What number your guess? > '))

        if guess_number == answer:
            print(f'Correct! answer is {guess_number}')
            break

        if guess_number > answer:
            print(f'{guess_number} is Too Heigh!')
        else:
            print(f'{guess_number} is Too Low!')

print('')
print('|---W E L C O M E---|')
print('')
print('[ Please guess your number in the range 0 - 100 ]')
print('')
print(' B-E-S-T  O-F  L-U-C-K ')
print('')
print('**************************')
print('')
numbers_game()