package logparser;

/**
 * LogEntry.java
 *
 * Holds a single parsed log record: its position in the file,
 * the severity level, and the raw log text (possibly multi-line).
 */
public class LogEntry {

    private final int    lineNo;
    private final String severity;
    private final String rawText;

    public LogEntry(int lineNo, String severity, String rawText) {
        this.lineNo   = lineNo;
        this.severity = severity;
        this.rawText  = rawText;
    }

    public int    getLineNo()   { return lineNo; }
    public String getSeverity() { return severity; }
    public String getRawText()  { return rawText; }

    @Override
    public String toString() { return rawText; }
}
