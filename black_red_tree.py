class Node:

  def __init__(self,
               data,
               data_entity,
               color='red',
               left=None,
               right=None,
               parent=None):
    self.data = data
    self.data_entity = data_entity
    self.color = color  # 'red' or 'black'
    self.left = left
    self.right = right
    self.parent = parent


class RedBlackTree:

  def __init__(self):
    self.TNULL = Node(0, None)
    self.TNULL.color = 'black'
    self.root = self.TNULL

  def __rotate_left(self, x):
    y = x.right
    x.right = y.left
    if y.left != self.TNULL:
      y.left.parent = x

    y.parent = x.parent
    if x.parent is None:
      self.root = y
    elif x == x.parent.left:
      x.parent.left = y
    else:
      x.parent.right = y

    y.left = x
    x.parent = y

  def __rotate_right(self, x):
    y = x.left
    x.left = y.right
    if y.right != self.TNULL:
      y.right.parent = x

    y.parent = x.parent
    if x.parent is None:
      self.root = y
    elif x == x.parent.right:
      x.parent.right = y
    else:
      x.parent.left = y

    y.right = x
    x.parent = y

  def __fix_insert(self, k):
    while k.parent.color == 'red':
      if k.parent == k.parent.parent.right:
        u = k.parent.parent.left
        if u.color == 'red':
          u.color = 'black'
          k.parent.color = 'black'
          k.parent.parent.color = 'red'
          k = k.parent.parent
        else:
          if k == k.parent.left:
            k = k.parent
            self.__rotate_right(k)
          k.parent.color = 'black'
          k.parent.parent.color = 'red'
          self.__rotate_left(k.parent.parent)
      else:
        u = k.parent.parent.right

        if u.color == 'red':
          u.color = 'black'
          k.parent.color = 'black'
          k.parent.parent.color = 'red'
          k = k.parent.parent
        else:
          if k == k.parent.right:
            k = k.parent
            self.__rotate_left(k)
          k.parent.color = 'black'
          k.parent.parent.color = 'red'
          self.__rotate_right(k.parent.parent)
      if k == self.root:
        break
    self.root.color = 'black'

  def insert(self, key, entity):
    node = Node(key, entity)
    node.parent = None
    node.data = key
    node.left = self.TNULL
    node.right = self.TNULL
    node.color = 'red'

    y = None
    x = self.root

    while x != self.TNULL:
      y = x
      if node.data < x.data:
        x = x.left
      else:
        x = x.right

    node.parent = y
    if y is None:
      self.root = node
    elif node.data < y.data:
      y.left = node
    else:
      y.right = node

    if node.parent is None:
      node.color = 'black'
      return

    if node.parent.parent is None:
      return

    self.__fix_insert(node)

  def __fix_delete(self, x):
    while x != self.root and x.color == 'black':
      if x == x.parent.left:
        s = x.parent.right
        if s.color == 'red':
          s.color = 'black'
          x.parent.color = 'red'
          self.__rotate_left(x.parent)
          s = x.parent.right

        if s.left.color == 'black' and s.right.color == 'black':
          s.color = 'red'
          x = x.parent
        else:
          if s.right.color == 'black':
            s.left.color = 'black'
            s.color = 'red'
            self.__rotate_right(s)
            s = x.parent.right

          s.color = x.parent.color
          x.parent.color = 'black'
          s.right.color = 'black'
          self.__rotate_left(x.parent)
          x = self.root
      else:
        s = x.parent.left
        if s.color == 'red':
          s.color = 'black'
          x.parent.color = 'red'
          self.__rotate_right(x.parent)
          s = x.parent.left

        if s.left.color == 'black' and s.right.color == 'black':
          s.color = 'red'
          x = x.parent
        else:
          if s.left.color == 'black':
            s.right.color = 'black'
            s.color = 'red'
            self.__rotate_left(s)
            s = x.parent.left

          s.color = x.parent.color
          x.parent.color = 'black'
          s.left.color = 'black'
          self.__rotate_right(x.parent)
          x = self.root
    x.color = 'black'

  def __rb_transplant(self, u, v):
    if u.parent is None:
      self.root = v
    elif u == u.parent.left:
      u.parent.left = v
    else:
      u.parent.right = v
    v.parent = u.parent

  def __delete_node_helper(self, node, key):
    z = self.TNULL
    while node != self.TNULL:
      if node.data == key:
        z = node

      if node.data <= key:
        node = node.right
      else:
        node = node.left

    if z == self.TNULL:
      print("Key not found in the tree")
      return

    y = z
    y_original_color = y.color
    if z.left == self.TNULL:
      x = z.right
      self.__rb_transplant(z, z.right)
    elif z.right == self.TNULL:
      x = z.left
      self.__rb_transplant(z, z.left)
    else:
      y = self.__minimum(z.right)
      y_original_color = y.color
      x = y.right
      if y.parent == z:
        x.parent = y
      else:
        self.__rb_transplant(y, y.right)
        y.right = z.right
        y.right.parent = y

      self.__rb_transplant(z, y)
      y.left = z.left
      y.left.parent = y
      y.color = z.color
    if y_original_color == 'black':
      self.__fix_delete(x)

  def delete_node(self, data):
    self.__delete_node_helper(self.root, data)

  def minimum(self):
    return self.__minimum(self.root)

  def __minimum(self, node):
    while node.left != self.TNULL:
      node = node.left
    return node

  def __maximum(self, node):
    while node.right != self.TNULL:
      node = node.right
    return node

  def print_tree(self):
    self.__print_helper(self.root, "", True)

  def __print_helper(self, node, indent, last):
    if node != self.TNULL:
      print(indent, end='')
      if last:
        print("R----", end='')
        indent += "     "
      else:
        print("L----", end='')
        indent += "|    "

      s_color = "RED" if node.color == "red" else "BLACK"
      print(f'{node.data}({s_color})')
      self.__print_helper(node.left, indent, False)
      self.__print_helper(node.right, indent, True)

  def __str_helper(self, node, indent, last, result):
    if node != self.TNULL:
      result.append(indent)
      if last:
        result.append("R----")
        indent += "     "
      else:
        result.append("L----")
        indent += "|    "

      s_color = "RED" if node.color == "red" else "BLACK"
      result.append(f'{node.data}({s_color})\n')
      self.__str_helper(node.left, indent, False, result)
      self.__str_helper(node.right, indent, True, result)

  def __str__(self):
    result = []
    self.__str_helper(self.root, "", True, result)
    return ''.join(result)


if __name__ == "__main__":
  bst = RedBlackTree()

  bst.insert(55, None)
  bst.insert(40, None)
  bst.insert(65, None)
  bst.insert(60, None)
  bst.insert(75, None)
  bst.insert(57, None)

  bst.print_tree()

  print("\nCurrent minimum:", bst.minimum().data)

  print("\nAfter deleting an element")
  bst.delete_node(40)
  bst.print_tree()

  print("\nNew minimum:", bst.minimum().data)
