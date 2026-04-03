#include <stdio.h>

typedef struct{
    int count;
    int age;
}addone;

void addtwo(addone * a){
    printf("current value for count: %d\n", (*a).count);
    (*a).count++;
    printf("value for count is now %d\n", (*a).count);
    printf("value for age is %d\n", (*a).age);
}

int main(){
    addone b;
    b.count = 0;
    b.age = 1;

    addtwo(&b); /* passing in dereference value of b */
}