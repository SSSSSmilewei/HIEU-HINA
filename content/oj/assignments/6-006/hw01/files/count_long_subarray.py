def count_long_subarray(A):
    '''
    Input:  A     | Python Tuple of positive integers
    Output: count | number of longest increasing subarrays of A
    '''
    count = 0
    ##################
    # YOUR CODE HERE #
    ##################
    return count


def main():
    import sys
    data = sys.stdin.read().split()
    n = int(data[0])
    A = tuple(int(x) for x in data[1:1 + n])
    print(count_long_subarray(A))


if __name__ == "__main__":
    main()
