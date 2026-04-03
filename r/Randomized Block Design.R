#load data
df2 <- read.csv("fastfood-1.csv", header=TRUE); df2

r = c(t(as.matrix(df2)))
r

f = c("Item1", "Item2", "Item3")
k = 6
n = 3
tm = gl(n, 1, n*k, factor(f))
tm

blk = gl(n, k, k*n)
blk

av = aov(r~tm +blk)

summary(av)
