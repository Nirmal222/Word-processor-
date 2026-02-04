from pyspark.sql import SparkSession
import sys

def main(input_path, output_path, target_count):
    """
    Distributed Word Frequency Finder using Apache Spark.
    
    This script is designed to run on a cluster (e.g., AWS EMR, Databricks).
    It defines a DAG (Directed Acyclic Graph) of transformations that is executed 
    lazily and distributed across all available worker nodes.
    
    Args:
        input_path (str): S3 or HDFS path to input data (e.g., "s3://my-bucket/data/").
                          Spark can accept a directory and will process all files inside.
        output_path (str): S3 or HDFS path to write results.
        target_count (int): Frequency to filter by.
    """
    
    # Initialize Spark Session (The entry point to the cluster)
    spark = SparkSession.builder \
        .appName("MassiveScaleWordFrequency") \
        .getOrCreate()
    
    # 1. Read Data (Distributed)
    # spark.sparkContext.textFile reads files into an RDD (Resilient Distributed Dataset)
    # This operation is distributed: different blocks of files are read by different nodes.
    # Handles Petabytes of data by splitting it into "partitions".
    lines = spark.sparkContext.textFile(input_path)
    
    # 2. Tokenize (Map Phase)
    # flatMap: Takes one line -> Returns multiple words
    # This runs in parallel on every line on every node.
    words = lines.flatMap(lambda line: line.split())
    
    # 3. Map to Pairs
    # Convert each word to a tuple (word, 1)
    word_pairs = words.map(lambda word: (word, 1))
    
    # 4. Aggregate (Reduce Phase)
    # reduceByKey: Shuffles data across the network so all "word" keys end up on the same node,
    # then adds their counts. This is the heavy lifting.
    word_counts = word_pairs.reduceByKey(lambda a, b: a + b)
    
    # 5. Filter (Distributed)
    # Keep only words that appeared exactly target_count times
    target_words = word_counts.filter(lambda pair: pair[1] == int(target_count))
    
    # 6. Output (Action)
    # Save the results to the output path.
    # We map back to just the word (discarding the count since it's known to be target_count)
    final_output = target_words.map(lambda pair: pair[0])
    
    final_output.saveAsTextFile(output_path)
    
    print(f"Job Finished. Results saved to {output_path}")
    spark.stop()

if __name__ == "__main__":
    # Example usage when submitting to a cluster:
    # spark-submit spark_word_frequency.py s3://my-bucket/input/ s3://my-bucket/output/ 42
    
    if len(sys.argv) != 4:
        print("Usage: spark_word_frequency.py <input_path> <output_path> <target_count>")
        sys.exit(1)
        
    input_p = sys.argv[1]
    output_p = sys.argv[2]
    target_p = sys.argv[3]
    main(input_p, output_p, target_p)
