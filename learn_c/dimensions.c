#include <stdio.h>

int main(){
    int array1[3][4] = {1, 2, 3, 4, 5, 6,7, 8, 9, 10, 11, 12};
    /* same as {1, 2, 3, 4}, {5, 6, 7, 8}, {9, 10, 11, 12} */
    int _num = array1[1][1]; /* should return 6 */
    printf("array num at a[1][1] %d", _num);
    return 0;

}