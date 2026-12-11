def satisfying_booking(R):
    '''
    Input:  R | Tuple of |R| talk request tuples (s, t)
    Output: B | Tuple of room booking triples (k, s, t)
              | that is the booking schedule that satisfies R
    '''
    ##################
    # YOUR CODE HERE #
    ##################
    return tuple(B)


def main():
    import sys
    data = sys.stdin.read().split()
    m = int(data[0])
    R = []
    idx = 1
    for _ in range(m):
        R.append((int(data[idx]), int(data[idx + 1])))
        idx += 2
    B = satisfying_booking(tuple(R))
    print('\n'.join('%d %d %d' % b for b in B))


if __name__ == "__main__":
    main()
