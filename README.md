# Word Frequency Finder Examples

This project contains two solutions for finding words with a specific frequency in large text files. Choose the solution that best fits your scale.

## 1. Local Parallel Processor (`word_search_processor.py`)

**Best for**: Single files up to ~100GB running on a single powerful machine.

### How it works
- **Byte-Range Reading**: Instead of splitting the file physically (which is slow and uses disk space), it logically divides the file into byte ranges.
- **Parallel processing**: Uses Python's `multiprocessing` to assign each byte range to a CPU core.
- **Smart Boundaries**: Automatically handles words that span across chunk boundaries so nothing is missed or double-counted.

### Usage
```python
from word_search_processor import find_words_with_frequency

# Find all words that appear exactly 42 times
matching_words = find_words_with_frequency("my_large_file.txt", 42)
print(matching_words)
```

## 2. Distributed Processor (`spark_word_frequency.py`)

**Best for**: Massive scale (Petabytes, 200M+ users/hour) running on a cloud cluster.

### How it works
- **Distributed Computing**: Uses **Apache Spark** to distribute the workload across a cluster of servers (10s to 1000s of nodes).
- **MapReduce**: 
    1.  **Map**: Splits text into words across the cluster.
    2.  **Reduce**: Aggregates counts for each word globally.
    3.  **Filter**: Selects only words matching your target frequency.

### Usage
This script must be submitted to a Spark cluster (AWS EMR, Databricks, etc.).

```bash
# General syntax
spark-submit spark_word_frequency.py <input_uri> <output_uri> <target_frequency>

# Example
spark-submit spark_word_frequency.py s3://my-bucket/data/ s3://my-bucket/results/ 42
```

## Scalability Note
*   **Local Script**: Limited by the CPU/RAM of **one machine**.
*   **Spark Script**: Scalability is theoretically **unlimited**; just add more nodes to your cluster to handle more data.
