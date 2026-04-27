import sys


init_array = [1, 3, 2, 0, 7, 8, 1, 3, 0, 6, 7, 1]
separator = 0
empty_block = "X"

def counting_sort_block(block):
    if not block:
        return empty_block
    
    # Count the occurrences of each digit (1-9) in the block
    counts = [0] * 10
    for num in block:
        counts[num] += 1
    
    # Rebuilt the sorted block based on the counts
    sorted_block = ""
    # here digit allows us to sort the block in ascending order without the need of a comparison-based sorting algorithm
    for digit in range(1, 10):
        sorted_block += str(digit) * counts[digit]
        
    return sorted_block




def sort_block_array(myArray):
    if not myArray:
        return empty_block
    
    result = []
    current_block = []
    
    # Add a separator at the end to ensure the last block is processed
    for num in list(myArray) + [separator]:
        if num > 9:
            sys.exit("Error: All numbers must be between 0 and 9.")
        if num == separator:
            if not current_block:
                result.append(empty_block)
            else:
                # sort the block
                current_block = counting_sort_block(current_block)
                # join numbers it as a string
                current_sort_block = [str(x) for x in current_block]
                result.append("".join(current_sort_block))
            current_block = []
        else:
            current_block.append(num)
    return " ".join(result)


print(sort_block_array([2, 1, 0, 0, 3, 4]))
print(sort_block_array(init_array))
print(f"Salida 1: {sort_block_array([1, 3, 2, 0, 7, 8, 1, 3, 0, 6, 7, 1])}")
print(f"Salida 2: {sort_block_array([0, 2, 1, 0, 0, 3, 4])}")