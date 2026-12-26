import java.io.*;
import java.sql.*;
import java.util.concurrent.*;

public class LogAggregator {
    private static final String DB_URL = "jdbc:mysql://localhost:3306/server_logs_db";
    private static final String DB_USER = "root";
    private static final String DB_PASS = "2s3k4m5s"; // Replace with your password

    public static void main(String[] args) throws InterruptedException {
        long startTime = System.currentTimeMillis();

        File logDir = new File("logs");
        File[] logFiles = logDir.listFiles((dir, name) -> name.endsWith(".log"));

        if (logFiles == null || logFiles.length == 0) {
            System.out.println("No log files found!");
            return;
        }

        // Create a pool of 4 worker threads
        ExecutorService executor = Executors.newFixedThreadPool(4);

        for (File file : logFiles) {
            executor.submit(() -> processLogFile(file));
        }

        executor.shutdown();
        executor.awaitTermination(5, TimeUnit.MINUTES);

        long duration = System.currentTimeMillis() - startTime;
        System.out.println("All files processed concurrently in " + duration + " ms!");
    }

    private static void processLogFile(File file) {
        String insertSQL = "INSERT INTO server_logs (log_timestamp, server_node, log_level, latency_ms, message) VALUES (?, ?, ?, ?, ?)";

        try (
            Connection conn = DriverManager.getConnection(DB_URL, DB_USER, DB_PASS);
            PreparedStatement pstmt = conn.prepareStatement(insertSQL);
            BufferedReader reader = new BufferedReader(new FileReader(file))
        ) {
            conn.setAutoCommit(false);
            String line;
            int batchCount = 0;

            while ((line = reader.readLine()) != null) {
                String[] parts = line.split(" \\| ");
                if (parts.length != 5) continue;

                pstmt.setString(1, parts[0].trim());
                pstmt.setString(2, parts[1].trim());
                pstmt.setString(3, parts[2].trim());
                pstmt.setInt(4, Integer.parseInt(parts[3].trim()));
                pstmt.setString(5, parts[4].trim());
                pstmt.addBatch();
                batchCount++;

                if (batchCount % 1000 == 0) {
                    pstmt.executeBatch();
                    conn.commit();
                }
            }
            pstmt.executeBatch();
            conn.commit();
            System.out.println(Thread.currentThread().getName() + " finished " + file.getName());

        } catch (Exception e) {
            System.err.println("Error processing " + file.getName() + ": " + e.getMessage());
        }
    }
}
