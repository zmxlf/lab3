import random

def partition(arr, left, right):
    pivot_idx = random.randint(left, right)
    arr[pivot_idx], arr[right] = arr[right], arr[pivot_idx]
    
    pivot = arr[right]
    i = left
    
    for j in range(left, right):
        if arr[j] <= pivot:
            arr[i], arr[j] = arr[j], arr[i]
            i += 1
            
    arr[i], arr[right] = arr[right], arr[i]
    return i

def quickselect(arr, k):
    left = 0
    right = len(arr) - 1
    target = k - 1
    
    while left <= right:
        pivot_idx = partition(arr, left, right)
        
        if pivot_idx == target:
            return arr[:k]
        elif pivot_idx < target:
            left = pivot_idx + 1
        else:
            right = pivot_idx - 1
            
    return arr[:k]