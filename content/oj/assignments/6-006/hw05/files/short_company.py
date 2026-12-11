def short_company(C, P, n, k):
    '''
    Input:  C | Tuple of s = |C| strings representing names of companies
            P | Tuple of s lists each of size nk representing prices
            n | Number of days of price information
            k | Number of prices in one day
    Output: c | Name of a company with highest shorting value
            S | List containing a longest subsequence of 
              | decreasing prices from c that doesn't skip days
    '''
    c = C[0]
    S = []
    ##################
    # YOUR CODE HERE #
    ##################
    return (c, S)

def main():
    import sys
    data = sys.stdin.read().split('\n')
    s, n, k = map(int, data[0].split())
    C = []
    for i in range(s):
        C.append(data[1 + i].rstrip('\r\n'))
    P = []
    for i in range(s):
        row = list(map(int, data[1 + s + i].split()))
        assert len(row) == n * k
        P.append(tuple(row))
    c, S = short_company(tuple(C), tuple(P), n, k)
    idx = None
    for i in range(s):
        if c == C[i]:
            idx = i
            break
    if idx is None:
        print(-1)
        return
    for j in range(1, len(S)):
        if S[j] >= S[j - 1]:
            print(-1)
            return
    q = 0
    p = P[idx]
    for j in range(len(p)):
        if q < len(S) and p[j] == S[q]:
            q += 1
    if q != len(S):
        print(-1)
        return
    print(c)
    print(len(S))


if __name__ == "__main__":
    main()
