def count_anagram_substrings(T, S):
    '''
    Input:  T | String
            S | Tuple of strings S_i of equal length k < |T|
    Output: A | Tuple of integers a_i:
              | the anagram substring count of S_i in T
    '''
    ##################
    # YOUR CODE HERE #
    ##################
    return tuple(A)


def main():
    import sys
    data = sys.stdin.read().split('\n')
    T = data[0].strip()
    k, q = map(int, data[1].split())
    S = tuple(data[2 + i].strip() for i in range(q))
    print('\n'.join(str(a) for a in count_anagram_substrings(T, S)))


if __name__ == "__main__":
    main()
