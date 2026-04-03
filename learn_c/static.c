   #include <stdio.h>
   int sum (int num) {
       static int sum = 0;
       sum = sum + num;
       return sum;
   }

   int main() {
       printf("%d \n",sum(55));
       printf("%d \n",sum(45));
       printf("%d \n",sum(50));
       return 0;
   }