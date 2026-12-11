from avl_tree import AVL_Node, AVL_Tree
from set_avl_tree import BST_Node, Set_AVL_Tree
#######################################
# DO NOT REMOVE THIS IMPORT STATEMENT #
# DO NOT MODIFY IMPORTED CODE         #
#######################################

class Key_Val_Item:
    def __init__(self, key, val):
        self.key = key
        self.val = val

    def __str__(self):
        return "%s,%s" % (self.key, self.val)

class Part_B_Node(BST_Node):
    def subtree_update(A):
        super().subtree_update()
        #########################################
        # ADD ANY NEW SUBTREE AUGMENTATION HERE #
        #########################################

class Part_B_Tree(Set_AVL_Tree):
    def __init__(self):
        super().__init__(Part_B_Node)

    def max_prefix(self):
        '''
        Output: (k, s) | a key k stored in tree whose
                       | prefix sum s is maximum
        '''
        k, s = 0, 0
        ##################
        # YOUR CODE HERE #
        ##################
        return (k, s)


def main():
    import sys
    data = sys.stdin.read().split('\n')
    q = int(data[0])
    B = Part_B_Tree()
    out = []
    for i in range(1, q + 1):
        op = data[i].split()
        if op[0] == '+':
            B.insert(Key_Val_Item(int(op[1]), int(op[2])))
        elif op[0] == '?':
            k, s = B.max_prefix()
            out.append(str(s))
    print('\n'.join(out))


if __name__ == "__main__":
    main()
