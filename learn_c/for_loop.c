#include <stdio.h>

int main() {
    int array[] = { 1, 2, 3, 4, 5, 6, 7, 8, 9, 10 };
    int factorial = 1;
    int i;
    int size = sizeof(array) / sizeof(array[0]);

    printf("size of array is %d \n", array[9]);
  /* calculate the factorial using a for loop  here*/
    for(i=1; i<size; i++)
    {
       
       factorial *= i;
       printf("The factorial of %d  : %d \n", i, factorial);
    }
    /*int fact = array[-1]; */
  printf("10! is %d.\n", factorial); 
}