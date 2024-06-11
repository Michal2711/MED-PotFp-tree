
# MED-PotFp-tree

Przykładowe zastosowanie algorytmu dla zadanego zbioru transakcji wygląda następująco:

## Budowanie drzewa i wyciąganie reguł asocjacyjnych

### Przykładowe transakcje:

```python
transactions = [
    ['f', 'a', 'c', 'd', 'g', 'i', 'm', 'p'],
    ['a', 'b', 'c', 'f', 'l', 'm', 'o'],
    ['b', 'f', 'h', 'j', 'o'],
    ['b', 'c', 'k', 's', 'p'],
    ['a', 'f', 'c', 'e', 'l', 'p', 'm', 'n'],
]
```

### Parametry:

- `threshold = 2`
- `min_support = 3`

### Tworzenie drzewa i reguł asocjacyjnych:

```python
tree = PotFPTree(transactions, threshold, min_support)
patterns = tree.mine_patterns()
```

### Tworzenie podrzewa i reguł asocjacyjnych:

```python
subtree = tree.create_subtree()
subtree_patterns = subtree.mine_patterns()
```

## Aktualizacja transakcji:

### Nowe transakcje:

```python
new_transactions = [
    ['a', 'c', 'f', 'm', 'g', 'o', 'l'],
    ['f', 'b', 'a', 'c', 'l', 'm', 'o', 'n']
]
```

### Aktualizacja drzewa:

```python
tree.update_tree(new_transactions)
new_patterns = tree.mine_patterns()
```
