#load data
df3 <- read.csv("fastfood-3.csv", header=TRUE); df3

r = c(t(as.matrix(df3)))
r
r = c(as.matrix(df3))
r


f1 = c("Item1", "Item2", "Item3")
f2 = c("East", "West")

k1 = length(f1)
k2 = length(f2)

n=4

tm1 = gl(k1, 1, n*k1*k2, factor(f1))
tm

tm2 = gl(k2, n*k1, n*k1*k2, factor(f2))
tm2

av = aov(r~tm1*tm2)

