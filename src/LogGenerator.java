import java.io.BufferedWriter;
import java.io.FileWriter;
import java.io.IOException;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.Random;

public class LogGenerator {
    public static void main(String[] args) throws IOException {
        String[] levels = {"INFO", "INFO", "INFO", "WARN", "ERROR"};
        String[] messages = {
            "Auth request processed",
            "Biometric template matched",
            "High latency detected on node",
            "Database connection timeout",
            "Invalid checksum payload"
        };
        Random rand = new Random();
        DateTimeFormatter fmt = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss");

        for (int fileIdx = 1; fileIdx <= 10; fileIdx++) {
            String fileName = "logs/server_node_" + fileIdx + ".log";
            try (BufferedWriter writer = new BufferedWriter(new FileWriter(fileName))) {
                for (int i = 0; i < 5000; i++) {
                    String ts = LocalDateTime.now().minusSeconds(rand.nextInt(86400)).format(fmt);
                    String level = levels[rand.nextInt(levels.length)];
                    int latency = level.equals("ERROR") ? 500 + rand.nextInt(1500) : 10 + rand.nextInt(150);
                    String msg = messages[rand.nextInt(messages.length)];

                    writer.write(ts + " | NODE_" + fileIdx + " | " + level + " | " + latency + " | " + msg);
                    writer.newLine();
                }
            }
        }
        System.out.println("Success! Generated 10 log files (50,000 total lines) in logs/");
    }
}
