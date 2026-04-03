#include <stdio.h>

void loop(){
    int my_array[] = {1,2,3,4,5};

    for (int i=0; i<5; i++){
        printf("The arary loop %d\n", my_array[i]);
    }
}

void check_loop(){
    int a[] = {1,2,3,5,6,7};
    int i = 0;

    while(i < 5){
        if(a[i] < 5){
            printf("This number is less than 5: %d\n", a[i]);
            i++;
            continue;
            
        }
        printf("This is larger than 5 and breaks the loop %d\n", a[i]);
        i++;

    }

}

int main(){
    check_loop();
}