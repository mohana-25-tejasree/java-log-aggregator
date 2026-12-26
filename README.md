# Multi-Threaded Server Log Aggregator (Java, JDBC, MySQL)

A concurrent backend log-ingestion application built in **Java** using `ExecutorService` thread pools and **JDBC batch processing** to parse high-volume server logs and load them into **MySQL**.

## Key Features
* **Synthetic Log Generation (`src/LogGenerator.java`):** Simulates 10 distributed server nodes generating 50,000 timestamped log entries across `INFO`, `WARN`, and `ERROR` severity levels.
* **Concurrent File Processing (`src/LogAggregator.java`):** Utilizes a fixed thread pool (`Executors.newFixedThreadPool(4)`) to read and parse multiple log files simultaneously.
* **High-Throughput JDBC Batching:** Uses `PreparedStatement`, `addBatch()`, and manual transaction commits (`setAutoCommit(false)`) every 1,000 records to minimize database network round-trips.
* **Indexed Relational Storage:** Stores parsed records in an indexed MySQL schema (`idx_level_server`) for fast latency and error-rate aggregation.

## 📊 Live Monitoring Dashboard
![Server Log Monitor](dashboard.png)
