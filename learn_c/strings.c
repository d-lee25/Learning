#include <stdio.h>
#include <string.h>

void print_stuff() {
    char dest[20]="Hello";
    char src[20]="World";
    printf("lenght of %s is %lu \n", dest, strlen(dest));
    strncat(dest,src,3);
    printf("%s\n",dest);
    strncat(dest,src,20);
    printf("%s\n",dest);
}

int main(){
    print_stuff();
}