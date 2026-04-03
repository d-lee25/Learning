#include <stdio.h>

void guessNumber(int guess) {
    // TODO: guessing for number 555
    if (guess > 555){
        printf("Your guess is to high!  %d", guess);
        printf("\n");
    }else if (guess < 555) {
        printf("Your guess is too low!  %d", guess);
        printf("\n");

    }else{
        printf("Your guess is right on the money!!! %d", guess);
    }
}

int main() {
    guessNumber(500);
    guessNumber(600);
    guessNumber(555);
}