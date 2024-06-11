import networkx as nx
import matplotlib.pyplot as plt
from collections import Counter

class TreeNode:
    def __init__(self, item, count=1):
        self.item = item
        self.count = count
        self.parent = None
        self.children = {}
        self.link = None

    def increment(self, count):
        self.count += count

    def __str__(self) -> str:
        if self.link:
            return f'Item: {self.item} with count: {self.count} has children: {self.children} and link {self.link}'
        if self.parent:
            return f'Item: {self.item} with count: {self.count} has children: {self.children} and parent {self.parent.item}'
        else:
            return f'Item: {self.item} with count: {self.count} has children: {self.children}'


class PotFPTree:
    def __init__(self, transactions, threshold, min_support):
        self.threshold = threshold
        self.min_support = min_support
        item_counts = self.find_frequent_items(transactions)
        self.frequent_items = self.filter_frequent_items(item_counts)
        self.frequent_items = self.sort_frequent_items(self.frequent_items)
        self.item_order = {item: i for i, item in enumerate(self.frequent_items.keys())}
        self.header_table = self.build_header_table()
        self.root = self.build_tree(transactions)

    def find_frequent_items(self, transactions):
        # Count the occurrences of items in transactions
        item_counts = {}
        for transaction in transactions:
            for item in transaction:
                item_counts[item] = item_counts.get(item, 0) + 1
        return item_counts

    def filter_frequent_items(self, item_counts):
        # Filter items based on the given threshold
        return {item: count for item, count in item_counts.items() if count >= self.threshold}

    def sort_frequent_items(self, frequent_items):
        return dict(sorted(frequent_items.items(), key=lambda item: (-item[1])))

    def build_header_table(self):
        # Initialize the header table for frequent items
        header_table = {}
        for item in self.frequent_items:
            header_table[item] = None
        return header_table

    def sort_key(self, item):
        # Sorting key for items in transactions
        return (-self.frequent_items[item], self.item_order[item])

    def build_tree(self, transactions):
        # Build the Pot-FPTree
        root = TreeNode(None, None)
        consistent_order = list(self.frequent_items.keys())
        for transaction in transactions:
            filtered_transaction = [item for item in transaction if item in self.frequent_items]
            sorted_transaction = sorted(filtered_transaction, key=self.sort_key)
            consistent_transaction = [item for item in consistent_order if item in sorted_transaction]
            self.insert_tree(consistent_transaction, root)
        return root

    def insert_tree(self, items, node):
        # Recursively insert items into the tree
        if not items:
            return
        first_item = items[0]

        if first_item in node.children:
            node.children[first_item].increment(1)
        else:
            new_node = TreeNode(first_item)
            new_node.parent = node
            node.children[first_item] = new_node
            self.update_header_table(new_node)

        self.insert_tree(items[1:], node.children[first_item])

    def update_header_table(self, node):
        item = node.item
        if self.header_table[item] is None:
            self.header_table[item] = node
        else:
            current = self.header_table[item]
            while current.link is not None:
                current = current.link
            current.link = node

    def update_tree(self, new_transactions):
        # Update the Pot-FPTree with new transactions
        new_item_counts = self.find_frequent_items(new_transactions)
        for item, count in new_item_counts.items():
            if item in self.frequent_items:
                self.frequent_items[item] += count
            else:
                self.frequent_items[item] = count

        # Re-sort the frequent items and update the item order
        self.frequent_items = self.filter_frequent_items(self.frequent_items)
        self.frequent_items = self.sort_frequent_items(self.frequent_items)
        self.item_order = {item: i for i, item in enumerate(self.frequent_items.keys())}

        for item in self.frequent_items:
            if item not in self.header_table:
                self.header_table[item] = None

        consistent_order = list(self.frequent_items.keys())
        for transaction in new_transactions:
            filtered_transaction = [item for item in transaction if item in self.frequent_items]
            sorted_transaction = sorted(filtered_transaction, key=self.sort_key)
            consistent_transaction = [item for item in consistent_order if item in sorted_transaction]
            self.insert_tree(consistent_transaction, self.root)

    def mine_patterns(self):
        # Mine association patterns from the tree
        patterns = {}
        for item in self.header_table:
            patterns.update({item: self.mine_pattern(item)})
        return patterns

    def mine_pattern(self, item):
        # Generate conditional patterns for the given item
        conditional_patterns = []
        node = self.header_table[item]

        while node is not None:
            prefix_path = []
            parent = node.parent
            while parent is not None and parent.item is not None:
                prefix_path.append(parent.item)
                parent = parent.parent
            if prefix_path:
                conditional_patterns.extend([prefix_path] * node.count)
            node = node.link

        flattened_conditional_patterns = [item for sublist in conditional_patterns for item in sublist]
        item_counts = Counter(flattened_conditional_patterns)
        filtered_counts = {item: count for item, count in item_counts.items() if count >= self.threshold}
        return filtered_counts

    def create_subtree(self):
        filtered_items = {item: count for item, count in self.frequent_items.items() if count >= self.min_support}
        subtree = PotFPTree([], threshold=self.min_support, min_support=None)
        subtree.frequent_items = filtered_items
        subtree.item_order = {item: i for i, item in enumerate(subtree.frequent_items.keys())}
        subtree.header_table = subtree.build_header_table()
        subtree.root = TreeNode(None, None)

        def insert_subtree_items(node, subtree_node, valid_items):
            # Recursively insert items into the subtree
            if node.item in valid_items:
                subtree_node.item = node.item
                subtree_node.count = node.count
            for child in node.children.values():
                if child.item in valid_items:
                    if child.item not in subtree_node.children:
                        new_node = TreeNode(child.item, child.count)
                        subtree_node.children[child.item] = new_node
                        new_node.parent = subtree_node
                        subtree.update_header_table(new_node)
                    insert_subtree_items(child, subtree_node.children[child.item], valid_items)

        insert_subtree_items(self.root, subtree.root, set(filtered_items.keys()))
        return subtree

    def visualize_tree(self):
        def add_edges(graph, node, parent=None):
            if node.item is not None:
                graph.add_node(str(id(node)), label=f'{node.item}:{node.count}')
                if parent:
                    graph.add_edge(str(id(parent)), str(id(node)))
            for child in node.children.values():
                add_edges(graph, child, node)

        graph = nx.DiGraph()
        add_edges(graph, self.root)

        pos = nx.spring_layout(graph)
        labels = nx.get_node_attributes(graph, 'label')
        nx.draw(graph, pos, labels=labels, with_labels=True, arrows=True)
        plt.show()
