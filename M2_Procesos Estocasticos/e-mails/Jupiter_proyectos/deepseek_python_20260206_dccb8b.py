import math

# Problema 1
P_B_dado_F = 1500 / 3000
print("1. P(B|F) =", P_B_dado_F)

# Problema 2
P_A_or_B = 1/4 + 1/3
print("2. P(A ∪ B) =", P_A_or_B)

# Problema 3
P_B_given_Fut = 70 / (30 + 70)
print("3. P(Bal|Fut) =", P_B_given_Fut)

# Problema 4
n, k, p = 20, 7, 1/6
prob4 = math.comb(n, k) * (p**k) * ((1-p)**(n-k))
print("4. P(X=7) =", prob4)

# Problema 5
prob5 = 0.10 + 0.25 + 0.25 + 0.15
print("5. P(X ≤ 3) =", prob5)

# Problema 6 aproximación para n grande (ejemplo n=100)
n_val = 100
mu = -0.5 * n_val
sigma2 = n_val * 35 / 12
approx = (1 / math.sqrt(2 * math.pi * sigma2)) * math.exp(-mu**2 / (2 * sigma2))
print("6. Aprox P(S_n = 4n) para n=100:", approx)

# Problema 7
print("7. P(T > m | N(m)=0) = 1")