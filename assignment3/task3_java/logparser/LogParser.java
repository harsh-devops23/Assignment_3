package logparser;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/**
 * LogParser.java
 *
 * Reads a structured log file and returns the most recent entries
 * whose severity matches the requested set of levels.
 *
 * Assumed log-line format:
 *   [LEVEL] timestamp source() : message
 *
 * Lines that don't start with a recognised severity tag are treated
 * as continuations of the previous entry.
 */
public class LogParser {

    private static final Set<String> KNOWN_LEVELS =
        new HashSet<>(Arrays.asList("error", "warning", "info", "debug"));

    // ------------------------------------------------------------------ //
    // Public API                                                           //
    // ------------------------------------------------------------------ //

    /**
     * Parse the log file and return up to {@code limit} recent entries
     * whose severity is in {@code severities}.
     *
     * @param path       Path to the log file.
     * @param limit      Maximum number of entries to return.
     * @param severities Set of accepted severity strings (lowercase).
     * @return           Matching entries, most recent first.
     * @throws LogParserException on bad path or unrecognised severity.
     */
    public List<LogEntry> fetch(String path, int limit, Set<String> severities)
            throws LogParserException {

        checkPath(path);
        checkSeverities(severities);

        List<LogEntry> all = parseFile(path);

        List<LogEntry> matched = new ArrayList<>();
        for (int i = all.size() - 1; i >= 0 && matched.size() < limit; i--) {
            LogEntry e = all.get(i);
            if (severities.contains(e.getSeverity()))
                matched.add(e);
        }
        return matched;
    }

    // ------------------------------------------------------------------ //
    // Validation                                                           //
    // ------------------------------------------------------------------ //

    private void checkPath(String path) throws LogParserException {
        Path p = Paths.get(path);
        if (!Files.exists(p))
            throw new LogParserException("File not found: " + path);
        if (!Files.isRegularFile(p))
            throw new LogParserException("Not a regular file: " + path);
        if (!Files.isReadable(p))
            throw new LogParserException("File is not readable: " + path);
    }

    private void checkSeverities(Set<String> severities) throws LogParserException {
        if (severities == null || severities.isEmpty())
            throw new LogParserException("Specify at least one severity level.");
        for (String s : severities) {
            if (!KNOWN_LEVELS.contains(s.toLowerCase()))
                throw new LogParserException(
                    "Unknown severity level: '" + s + "'. "
                    + "Accepted: error, warning, info, debug.");
        }
    }

    // ------------------------------------------------------------------ //
    // Parsing                                                              //
    // ------------------------------------------------------------------ //

    private List<LogEntry> parseFile(String path) throws LogParserException {
        List<LogEntry> records = new ArrayList<>();
        try {
            List<String> lines = Files.readAllLines(Paths.get(path));

            String        activeSeverity = null;
            int           activeLine     = -1;
            StringBuilder activeText     = null;

            for (int idx = 0; idx < lines.size(); idx++) {
                String row      = lines.get(idx);
                String detected = identifySeverity(row);

                if (detected != null) {
                    if (activeSeverity != null)
                        records.add(new LogEntry(activeLine, activeSeverity,
                                                 activeText.toString()));
                    activeSeverity = detected;
                    activeLine     = idx + 1;
                    activeText     = new StringBuilder(row);
                } else if (activeText != null) {
                    activeText.append("\n").append(row);
                }
            }

            if (activeSeverity != null)
                records.add(new LogEntry(activeLine, activeSeverity,
                                         activeText.toString()));

        } catch (IOException ex) {
            throw new LogParserException("Read error: " + ex.getMessage(), ex);
        }
        return records;
    }

    /**
     * Return the lowercase severity label if this line starts a new log entry,
     * or null if it is a continuation line.
     */
    private String identifySeverity(String line) {
        if (line == null || line.isBlank()) return null;
        String trimmed = line.trim();

        for (String level : KNOWN_LEVELS) {
            String tag = level.toUpperCase();
            if (trimmed.startsWith("[" + tag + "]")
                    || trimmed.toUpperCase().startsWith(tag + ":")
                    || trimmed.toUpperCase().startsWith(tag + " "))
                return level;
        }
        return null;
    }
}
