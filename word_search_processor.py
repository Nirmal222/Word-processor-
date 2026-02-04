import os
import multiprocessing
import re
from collections import Counter

def _count_all_words_in_range(args):
    """
    Worker function to count all words in a specific byte range of a file.
    args: tuple (file_path, start_byte, end_byte)
    Returns: collections.Counter of all words found
    """
    file_path, start_byte, end_byte = args
    word_counts = Counter()
    
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            f.seek(start_byte)
            
            # Boundary handling: skip first line if not at start
            if start_byte > 0:
                f.readline()
            
            # Read lines until we pass end_byte
            while f.tell() < end_byte:
                line = f.readline()
                if not line:
                    break
                
                # Tokenize: Split on non-alphanumeric characters (simple and effective)
                # Filter out empty strings
                words = [w for w in re.split(r'\W+', line) if w]
                word_counts.update(words)
                
    except Exception as e:
        print(f"Error reading {file_path}: {e}")
        
    return word_counts

def find_words_with_frequency(file_path, target_count=42):
    """
    Finds all words in a large file that appear exactly `target_count` times.
    
    Args:
        file_path (str): Path to the large input file.
        target_count (int): The exact frequency to look for.
        
    Returns:
        list: A list of words that appear exactly `target_count` times.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"The file {file_path} does not exist.")

    file_size = os.path.getsize(file_path)
    cpu_count = os.cpu_count() or 1
    
    # Strategy: Byte-range reading with parallel workers
    num_chunks = cpu_count * 4
    chunk_size = file_size // num_chunks
    
    ranges = []
    for i in range(num_chunks):
        start = i * chunk_size
        if i == num_chunks - 1:
            end = file_size
        else:
            end = (i + 1) * chunk_size
        ranges.append((start, end))

    print(f"Processing file: {file_path}")
    print(f"File Size: {file_size / (1024*1024):.2f} MB")
    print(f"Strategy: {num_chunks} workers counting all words...")

    # Prepare arguments: (file_path, start, end) - No target word needed now
    search_args = [(file_path, start, end) for start, end in ranges]
    
    # Run parallel processing
    total_counts = Counter()
    with multiprocessing.Pool(processes=cpu_count) as pool:
        # map returns a list of Counters
        results = pool.map(_count_all_words_in_range, search_args)
        
        # Aggregate results
        for res in results:
            total_counts.update(res)
            
    # Filter for words with exactly target_count
    matching_words = [word for word, count in total_counts.items() if count == target_count]
    
    return sorted(matching_words)

if __name__ == "__main__":
    # Self-test block
    import random
    
    test_file_name = "test_frequency.txt"
    target_freq = 42
    
    target_word_1 = "ANSWER_TO_LIFE"
    target_word_2 = "DOUGLAS_ADAMS"
    distractor_word = "NOISE"
    
    print("Generating test file...")
    with open(test_file_name, 'w', encoding='utf-8') as f:
        # Inject exact targets
        for i in range(target_freq):
            f.write(f"Line {i} {target_word_1}.\n")
            f.write(f"Line {i} {target_word_2}.\n")
            
        # Inject distractor (target_freq + 10)
        for _ in range(target_freq + 10):
            f.write(f"This is just {distractor_word}.\n")
            
        # Random noise
        for i in range(1000):
             f.write(f"Random line {i} with distinct junk.\n")
            
    try:
        print("-" * 30)
        start_time = os.times().elapsed
        matches = find_words_with_frequency(test_file_name, target_freq)
        end_time = os.times().elapsed
        
        print("-" * 30)
        print(f"Looking for words with frequency: {target_freq}")
        print(f"Matches found: {matches}")
        print(f"Time taken:    {end_time - start_time:.4f} seconds")
        
        expected = sorted([target_word_1, target_word_2])
        if matches == expected:
            print("SUCCESS: Found exactly the expected words!")
        else:
            print(f"FAILURE: Expected {expected} but got {matches}")
            
    finally:
        if os.path.exists(test_file_name):
            os.remove(test_file_name)
