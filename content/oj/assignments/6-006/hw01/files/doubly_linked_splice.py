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
        new = Doubly_Linked_List_Node(x)
        new.next = self.head
        if self.head:
            self.head.prev = new
        else:
            self.tail = new
        self.head = new

    def insert_last(self, x):
        new = Doubly_Linked_List_Node(x)
        new.prev = self.tail
        if self.tail:
            self.tail.next = new
        else:
            self.head = new
        self.tail = new

    def delete_first(self):
        x = self.head.item
        self.head = self.head.next
        if self.head:
            self.head.prev = None
        else:
            self.tail = None
        return x

    def delete_last(self):
        x = self.tail.item
        self.tail = self.tail.prev
        if self.tail:
            self.tail.next = None
        else:
            self.head = None
        return x

    def remove(self, x1, x2):
        L2 = Doubly_Linked_List_Seq()
        ###########################
        # Part (b): Implement me! # 
        ###########################
        return L2

    def splice(self, x, L2):
        ###########################
        # Part (c): Implement me! # 
        ###########################
        pass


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
        elif op[0] == 'splice' and DS.head:
            i, n = int(op[1]), int(op[2])
            L = Doubly_Linked_List_Seq()
            L.build(range(n))
            x1 = DS.head.later_node(i)
            x2 = x1.next
            DS.splice(x1, L)
            assert x2 != None
            for _ in range(n):
                L = DS.remove(x1.next, x2.prev)
                x2 = x1.next
                DS.splice(x1, L)
    out.append(' '.join(str(x) for x in DS))
    print('\n'.join(out))


if __name__ == "__main__":
    main()
