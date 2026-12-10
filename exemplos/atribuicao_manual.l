    Y <- 0
[A] IF X1 != 0 GOTO B
    GOTO C
[B] X1 <- X1 - 1
    Y <- Y + 1
    Z <- Z + 1
    GOTO A
[C] IF Z != 0 GOTO D
    GOTO E
[D] Z <- Z - 1
    X1 <- X1 + 1
    GOTO C
