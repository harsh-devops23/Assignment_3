package logparser;

import java.util.Arrays;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.stream.Collectors;

/**
 * Main.java
 *
 * Entry point for the log-parser utility.
 *
 * Usage:
 *   java -cp . logparser.Main <file_path> [num_entries] [level1,level2,...]
 *
 * Examples:
 *   java -cp . logparser.Main server.log
 *   java -cp . logparser.Main server.log 5
 *   java -cp . logparser.Main server.log 5 error,warning
 *   java -cp . logparser.Main server.log 20 info,debug
 */
public class Main {

    private static final int    DEFAULT_LIMIT    = 10;
    private static final String DEFAULT_SEVERITY = "error";

    public static void main(String[] args) {
        // --- Argument validation ---
        if (args.length < 1) {
            System.err.println("[Error] Log file path is required.");
            System.err.println("Usage: java -cp . logparser.Main <file_path> [num_entries] [levels]");
            System.exit(1);
        }

        String filePath = args[0];

        int limit = DEFAULT_LIMIT;
        if (args.length >= 2) {
            try {
                limit = Integer.parseInt(args[1]);
                if (limit <= 0) throw new NumberFormatException();
            } catch (NumberFormatException e) {
                System.err.println("[Error] num_entries must be a positive integer. Got: " + args[1]);
                System.exit(1);
            }
        }

        Set<String> severities;
        if (args.length >= 3) {
            severities = Arrays.stream(args[2].split(","))
                               .map(String::trim)
                               .map(String::toLowerCase)
                               .filter(s -> !s.isEmpty())
                               .collect(Collectors.toSet());
        } else {
            severities = new HashSet<>();
            severities.add(DEFAULT_SEVERITY);
        }

        // --- Execute ---
        LogParser parser = new LogParser();
        try {
            List<LogEntry> hits = parser.fetch(filePath, limit, severities);

            if (hits.isEmpty()) {
                System.out.println("No matching entries found.");
            } else {
                System.out.printf("Showing %d most recent entry/entries for: %s%n%n",
                                  hits.size(), severities);
                System.out.println("=".repeat(80));
                for (LogEntry entry : hits) {
                    System.out.println(entry.getRawText());
                    System.out.println("-".repeat(80));
                }
            }

        } catch (LogParserException ex) {
            System.err.println("[Error] " + ex.getMessage());
            System.exit(1);
        }
    }
}
