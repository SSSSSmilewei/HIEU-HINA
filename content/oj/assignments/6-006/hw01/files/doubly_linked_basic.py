class Doubly_Linked_List_Node:
    def __init__(self, x):
        self.item = x
        self.prev = None
        self.next = None

    def later_node(self, i):
        if i == 0: return self
        assert self.next
        return self.next.later_node(i - 1)

class Doubly_Linked_List_Seq:
    def __init__(self):
        self.head = None
        self.tail = None

    def __iter__(self):
        node = self.head
        while node:
            yield node.item
            node = node.next

    def build(self, X):
        for a in X:
            self.insert_last(a)

    def insert_first(self, x):
        ###########################
        # Part (a): Implement me! #
        ###########################
        pass

    def insert_last(self, x):
        ###########################
        # Part (a): Implement me! #
        ###########################
        pass

    def delete_first(self):
        x = None
        ###########################
        # Part (a): Implement me! #
        ###########################
        return x

    def delete_last(self):
        x = None
        ###########################
        # Part (a): Implement me! #
        ###########################
        return x


def main():
    import sys
    data = sys.stdin.read().split('\n')
    q = int(data[0])
    DS = Doubly_Linked_List_Seq()
    out = []
    for k in range(1, q + 1):
        op = data[k].split()
        if op[0] == 'insert_first':
            DS.insert_first(int(op[1]))
        elif op[0] == 'insert_last':
            DS.insert_last(int(op[1]))
        elif op[0] == 'delete_first':
            out.append(str(DS.delete_first()))
        elif op[0] == 'delete_last':
            out.append(str(DS.delete_last()))
    out.append(' '.join(str(x) for x in DS))
    print('\n'.join(out))


if __name__ == "__main__":
    main()
